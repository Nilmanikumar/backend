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
token_all = "eyJhbGciOiJIUzI1NiIsImtpZCI6ImI5SjVaTDV3TkJLMytSbngiLCJ0eXAiOiJKV1QifQ.eyJpc3MiOiJodHRwczovL3lpbHh6ZG5mdHh1and0cmVycWthLnN1cGFiYXNlLmNvL2F1dGgvdjEiLCJzdWIiOiJkN2JhZDFlMS00ZDdmLTRkODctOTk2ZS04ZTA4MjJiYzM0NDkiLCJhdWQiOiJhdXRoZW50aWNhdGVkIiwiZXhwIjoxNzU3NDI1MTY0LCJpYXQiOjE3NTc0MjE1NjQsImVtYWlsIjoia3VtYXJuaWxtYW5pMjI2QGdtYWlsLmNvbSIsInBob25lIjoiIiwiYXBwX21ldGFkYXRhIjp7InByb3ZpZGVyIjoiZW1haWwiLCJwcm92aWRlcnMiOlsiZW1haWwiXX0sInVzZXJfbWV0YWRhdGEiOnsiZW1haWwiOiJrdW1hcm5pbG1hbmkyMjZAZ21haWwuY29tIiwiZW1haWxfdmVyaWZpZWQiOnRydWUsInBob25lX3ZlcmlmaWVkIjpmYWxzZSwic3ViIjoiZDdiYWQxZTEtNGQ3Zi00ZDg3LTk5NmUtOGUwODIyYmMzNDQ5In0sInJvbGUiOiJhdXRoZW50aWNhdGVkIiwiYWFsIjoiYWFsMSIsImFtciI6W3sibWV0aG9kIjoicGFzc3dvcmQiLCJ0aW1lc3RhbXAiOjE3NTc0MjE1NjR9XSwic2Vzc2lvbl9pZCI6IjI3NDc5NTYwLWJiM2MtNGU0ZS1iODQxLWVlY2E4NDFlMmVmNyIsImlzX2Fub255bW91cyI6ZmFsc2V9.xs8F8CDeSzIr4GBNKzZfYdv1nAFtbxY8QiXejsIfSy0"

url = os.environ.get("SUPABASE_URL")    
key = os.environ.get("SUPABASE_KEY")
supabase = create_client(url,key)

class CreateUserRequest(BaseModel):
    token: str
    grade_level: str
    subjects: List[str]
    skill_level: str




def get_user_id_from_token(access_token = r"eyJhbGciOiJIUzI1NiIsImtpZCI6ImI5SjVaTDV3TkJLMytSbngiLCJ0eXAiOiJKV1QifQ.eyJpc3MiOiJodHRwczovL3lpbHh6ZG5mdHh1and0cmVycWthLnN1cGFiYXNlLmNvL2F1dGgvdjEiLCJzdWIiOiJkN2JhZDFlMS00ZDdmLTRkODctOTk2ZS04ZTA4MjJiYzM0NDkiLCJhdWQiOiJhdXRoZW50aWNhdGVkIiwiZXhwIjoxNzU3MTkxNzM1LCJpYXQiOjE3NTcxODgxMzUsImVtYWlsIjoia3VtYXJuaWxtYW5pMjI2QGdtYWlsLmNvbSIsInBob25lIjoiIiwiYXBwX21ldGFkYXRhIjp7InByb3ZpZGVyIjoiZW1haWwiLCJwcm92aWRlcnMiOlsiZW1haWwiXX0sInVzZXJfbWV0YWRhdGEiOnsiZW1haWwiOiJrdW1hcm5pbG1hbmkyMjZAZ21haWwuY29tIiwiZW1haWxfdmVyaWZpZWQiOnRydWUsInBob25lX3ZlcmlmaWVkIjpmYWxzZSwic3ViIjoiZDdiYWQxZTEtNGQ3Zi00ZDg3LTk5NmUtOGUwODIyYmMzNDQ5In0sInJvbGUiOiJhdXRoZW50aWNhdGVkIiwiYWFsIjoiYWFsMSIsImFtciI6W3sibWV0aG9kIjoicGFzc3dvcmQiLCJ0aW1lc3RhbXAiOjE3NTcxODgxMzV9XSwic2Vzc2lvbl9pZCI6IjIxMWEyNTY2LTY3NTktNDcwOC04OTc2LTNiNjE3OTBkM2UzZCIsImlzX2Fub255bW91cyI6ZmFsc2V9.GfQnvtxCZcQFsN0tDgf_mDfv8xlYA7d3Jfpkp3GN7BQ"):
    """Converts jwt to uuid"""
    # Supabase JWTs are signed with your project's JWT secret
    try:
        payload = jwt.get_unverified_claims(access_token)
        return payload.get("sub")
    except:
        return False
    
def get_rank(id):
    try:
        user_id = get_user_id_from_token(token_all)
        response = supabase.table("Profile").select("id,points").execute()
        if not response.data:
            return None

        profiles = response.data

        # Sort by points descending
        profiles_sorted = sorted(profiles, key=lambda x: x['points'], reverse=True)

        # Create a list of points for binary search
        points_list = [p['points'] for p in profiles_sorted]

        # Find the index of the user in the sorted list
        user_index = next((i for i, p in enumerate(profiles_sorted) if p['id'] == user_id), None)
        if user_index is None:
            return None

        # Calculate rank, handling ties
        rank = 1
        last_points = None
        for idx, profile in enumerate(profiles_sorted):
            if profile['points'] != last_points:
                rank = idx + 1
                last_points = profile['points']
            if profile['id'] == user_id:
                return rank

    except Exception as e:
        return str(e)

def get_three_courses(user_id):
    # Fetch all courses
    try: 
        courses_resp = supabase.table("Courses").select("course_id, course_name, total_lesson").execute()
        all_courses = courses_resp.data
        print(courses_resp)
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
                    "total_lesson": course_info['total_lesson']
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
                    "total_lesson": course_info['total_lesson']
                })
        return result   
    except Exception as e:
        return str(e) 

app = FastAPI()

@app.get('/test')
def blank():
    return get_three_courses(get_user_id_from_token(token_all))
@app.post("/create_user")
def create_user(request: CreateUserRequest):
    """
    Registers new user data
    """
    try:
        id_ = get_user_id_from_token(request.token)
        if not id_:
            return {"success": False, "message": "Invalid token"}

        data = supabase.table("Profile").insert({
            "id": id_,
            "grade_level": request.grade_level,
            "subject": request.subjects,
            "skill_level": request.skill_level,
            "points": 0,
            # "last_update": request.last_update,
            "streak": 1,
            "level": 1,
            "exp": 0
        }).execute()

        return {"success": True, "message": "User created successfully"}

    except Exception as e:
        print(f"Error in create_user: {e}")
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
@app.post('/auth')
def autheticate(email = "kumarnilmani226@gmail.com",password = "Tv.py@2005"):
    try:
        session = supabase.auth.sign_in_with_password({"email":email,"password" : password})
        if not session:
            return {"message " : "Invalid Credintials"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    print(session)
    
    return {"access_token": session.session.access_token,
        "refresh_token": session.session.refresh_token,
        "user": session.user
        }

@app.get('/')
def f():
    return True

def generate_mission(id):
    active_course = []
    for i in active_course : 
        supabase.table("daily_mission").insert({
            "date" : date.today(),
            "id" : id,
            "course_id" : i,
            "finished" : 0,
            "total" : 3
        }).execute()




@app.post("/load")
def load(token):
    id_ = get_user_id_from_token(token)
    if not id_:
        return ({"success" : False , "message" : "Cannot get user id"})
    try : 
        # data = supabase.table("daily_mission").select("*").eq("date",date.now()).eq("id",id_).execute()
        # if not data:
        #     # Update daily missions
        #     generate_mission(id)
        

        data = supabase.table("Profile").select("*").eq("id",id_).execute()
        data = data.data[0]
        return {
            "points" : data["points"],
            "streak" : data["streak"],
            "level" : data["level"],
            "rank" : get_rank(id_),
            "course" : get_three_courses(id_)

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
    

