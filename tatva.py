from dotenv import load_dotenv
load_dotenv()
import os
from supabase import create_client
from fastapi import FastAPI,Path,HTTPException,Query
from jose import jwt
from pydantic import BaseModel
from typing import List, Optional
from datetime import date
import random
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime,timedelta
origins = [
    "http://localhost:8080",
    "http://127.0.0.1:8080",
]


url = os.environ.get("SUPABASE_URL")    
key = os.environ.get("SUPABASE_KEY")
supabase = create_client(url,key)

class CreateUserRequest(BaseModel):
    token: str
    grade_level: str
    subjects: List[str]
    skill_level: str
    name : str

def load_mission(uid):
    response = supabase.table("dailymission").select('id,uid,cid,progress,created_at').eq('uid',uid).order('created_at',desc=True).limit(3).execute()
    missions = response.data or []
    today = datetime.now().date()

    if(len(missions) < 3):
        new_missions = []
        for cid in [1,2,3]:
            data = {
                "uid" : uid,
                "cid" : cid,
                "progress" : 0
            }
            create_resp = supabase.table('dailymission').insert(data).execute()
            new_missions.append(create_resp.data[0])
        return {"missions": new_missions}
    mission_dates = []
    for m in missions:
        created_at_str = m['created_at']
        try:
            # Remove 'Z' if present and parse
            created_at = datetime.fromisoformat(created_at_str.rstrip('Z'))
        except ValueError:
            return {"error": f"Invalid timestamp format: {created_at_str}"}
        mission_dates.append(created_at.date())

    # 4. Check if all are from today
    if all(date == today for date in mission_dates):
        return {"missions": missions}




def get_user_id_from_token(access_token):
    """Converts jwt to uuid"""
    # Supabase JWTs are signed with your project's JWT secret
    try:
        payload = jwt.get_unverified_claims(access_token)
        return payload.get("sub")
    except:
        return False
    
def get_rank(id):
    try:
        # Get user id from token
        user_id = id

        # Fetch all profiles
        response = supabase.table("Profile").select("id,name,points").execute()
        if not response.data:
            return None

        profiles = response.data

        # Sort profiles by points descending
        profiles_sorted = sorted(profiles, key=lambda x: x['points'], reverse=True)

        # Calculate ranks (handling ties)
        rank_list = []
        last_points = None
        rank = 0
        for idx, profile in enumerate(profiles_sorted):
            if profile['points'] != last_points:
                rank = idx + 1
                last_points = profile['points']
            rank_list.append({**profile, "rank": rank})

        # Find current user
        user_profile = next((p for p in rank_list if p['id'] == user_id), None)
        if not user_profile:
            return None
        user_rank = user_profile["rank"]

        result = []

        # Determine which players to include
        if len(rank_list) <= 5:
            # Less than 5 players: return all
            for p in rank_list:
                result.append({
                    "rank": p["rank"],
                    "name": p["name"],
                    "points": p["points"]
                })
        else:
            # More than 5 players
            top5 = rank_list[:5]

            if user_rank <= 5:
                # User is in top 5
                for p in top5:
                    result.append({
                        "rank": p["rank"],
                        "name": p["name"],
                        "points": p["points"]
                    })
            else:
                # User outside top 5: include top 5 + user
                for p in top5:
                    result.append({
                        "rank": p["rank"],
                        "name": p["name"],
                        "points": p["points"]
                    })
                # Include user separately
                result.append({
                    "rank": user_profile["rank"],
                    "name": user_profile["name"],
                    "points": user_profile["points"]
                })

        return result

    except Exception as e:
        print("Error:", e)
        return None


def get_three_courses(user_id):
    # Fetch all courses
    try: 
        courses_resp = supabase.table("Courses").select("course_id, course_name, total_lesson,icon,next_level").execute()
        all_courses = courses_resp.data
        if not all_courses:
            return []
        
        # Fetch user's selected courses
        progress_resp = supabase.table("user_course").select("course_id, completed_lessons").eq("user_id", user_id).execute()
        user_progress = progress_resp.data

        # Map user's progress for fast lookup
        progress_dict = {p['course_id']: p['completed_lessons'] for p in user_progress}

        # Start result with user-selected courses
        result = []
        used_c_ids = set()
        for c_id, completed in progress_dict.items():
            course_info = next((c for c in all_courses if c['course_id'] == c_id), None)
            if course_info:
                result.append({
                    "course_name": course_info['course_name'],
                    "completed_lessons": completed,
                    "total_lesson": course_info['total_lesson'],
                    "icon" : course_info["icon"],
                    "next_level" : course_info["next_level"]
                })
                used_c_ids.add(c_id)

        # Fill remaining slots with random courses the user hasn't started
        # print(result) 
        remaining_slots = 3 - len(result)
        if remaining_slots > 0:
            remaining_courses = [c for c in all_courses if c['course_id'] not in used_c_ids]
            random_courses = random.sample(remaining_courses, k=min(remaining_slots, len(remaining_courses)))
            for course_info in random_courses:
                result.append({
                    "course_name": course_info['course_name'],
                    "completed_lessons": 0,
                    "total_lesson": course_info['total_lesson'],
                    "icon" : course_info["icon"],
                    "next_level" : course_info["next_level"]

                })
        return result   
    except Exception as e:
        return str(e) 
    
def get_preference(token):
    id_ = get_user_id_from_token(token)
    data = supabase.table("Profile").select("skill_level").eq("id",id_).execute()
    if(len(data.data) == 0) :
        return {"ans" : False}
    return {"ans" : data.data[0]["skill_level"]}

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # or ["*"] to allow all origins
    allow_credentials=True,  # allows sending cookies/auth headers
    allow_methods=["*"],     # allow GET, POST, etc.
    allow_headers=["*"],     # allow any headers
)

@app.post("/create_user")
def create_user(request: CreateUserRequest):
    """
    Registers new user data
    """


    #Fix streak check if last update == date then return that date if last update was one day behind streak += 1 if more than 2 reset it to 0
    try:
        id_ = get_user_id_from_token(request.token)
        if not id_:
            return {"success": False, "message": "Invalid token"}

        data = supabase.table("Profile").insert({
            "id": id_,
            "grade_level": request.grade_level,
            "subject": request.subjects,
            "skill_level": request.skill_level,
            "name" : request.name,
            "points": 0,    
            # "last_update": request.last_update,
            "streak": 1,
            "level": 1,
            "exp": 0
        }).execute()

        return {"success": True, "message": "User created successfully"}

    except Exception as e:
        print(f"Error in create_user: {e}")
        print(str(e))
        return {"success": False, "message": str(e)}
 
#For registering or opening course 
@app.post("/course")
def r_course(token,course_id):
    """Assuming that frontend has something like json that
    stores name and id or i can make css property 
    data-c_id="123"    -- as an attribute element
    div.dataset.c_id"""
    try:
        id_ = get_user_id_from_token(token)
        if not id_:
            return {
                "success" : False,
                "message" : "Unautorized acs    ess"
            }

        data = supabase.table("user_course").select("*").eq("user_id",id_).eq("course_id",course_id).execute()
        if data.data == []:
            inserted_data = supabase.table("user_course").insert({
                "user_id" : id_,
                "course_id" : course_id
            }).execute()
        return data    
    except Exception as e:
        return {
            "success" : False,
            "message" : str(e)
        }   

@app.post('/test')
def blank(token ):
    return get_preference(token)





@app.post("/load")
def load(token):
    id_ = get_user_id_from_token(token)
    if not id_:
        return ({"success" : False , "message" : "Cannot get user id"})
    try : 
        

        data = supabase.table("Profile").select("*").eq("id",id_).execute()
        data = data.data[0]
        return {
            "name" : data["name"],
            "points" : data["points"],
            "streak" : data["streak"],
            "level" : data["level"],
            "rank" : get_rank(id_),
            "course" : get_three_courses(id_),
            "daily_mission" : load_mission(id_)

        }
    except Exception  as e:
        return {"error" : str(e),
                "data" : data}

   
@app.post("/enter_tournament")
def enter_tournament(token:str,t_id:int,finished = False):
    try : 
        id_ = get_user_id_from_token(token)
        size = supabase.table("Tournament").select("curr_size , max_size").eq("t_id",t_id).execute()
        if(size.max_size <= size.curr_size):
            return ({
                "success" : False,
                "message" : "Max Size Reached"
            })
        data = supabase.table("User").insert({
            "user_id": id_ ,
            "t_id" : t_id,
            "score" : 0,
            "finished" : finished,
            "rank" : size.curr_size
        }).execute()

        # Update curr_size
        supabase.table("Tournament").update({"curr_size" : size.curr_size + 1}).eq("t_id", t_id).execute()
        t_array = supabase.table("Profile").select("tournament").eq("id",id_).execute()
        t_array.append(t_id)
        supabase.table("Tournament").update({"tournament" : t_array}).eq("t_id", t_id).execute()
        return {
            "success" : True,
            "message" : "Successfullly Enter tournament "
        }
    except : 
        return {
            "success" : False,
            "message" : "Unable to  enter data "
        }

    


# @app.post("/leave_tournament")
# def remove_tournament(token : str , t_id : int):
#     #remove t_id from profile table tournament array
#     #reduce size from tournament curr_size
#     # remove user_id and t_id from user_tournament table
#     pass 
# @app.post("/join-course")
# def join_course():
#     pass
    

