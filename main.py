from fastapi import FastAPI, Query, Path, HTTPException
from enum import Enum
from pydantic import BaseModel, Field, EmailStr
from typing import Optional , Union


app = FastAPI()


student_db = []
teacher_db = []


class Gender(str, Enum):
    MALE = "male"
    FEMALE = "female"


class Subject(str, Enum):
    PYTHON = "python"
    JAVA = "java"
    JAVASCRIPT = "javascript"
    NODE = "node"
    DJANGO = "django"
    FLASK = "flask"


class Address(BaseModel):
    city: str
    country: str = "Pakistan"


class TeacherCreate(BaseModel):
    name: str
    email: EmailStr
    subject: Subject


# patch model for teacher 
class TeacherUpdate(BaseModel):
    name : Optional[str] = None
    email : Optional[EmailStr] = None
    subject : Optional[Subject] = None



class StudentCreate(BaseModel):
    name: str = Field(..., min_length=3)
    age: int = Field(..., gt=0, le=100)
    email: EmailStr
    gender: Gender
    favorite_subject: Subject
    is_favorite: bool
    address: Address
    advisor: Optional[TeacherCreate] = None

# update student schema
class StudentUpdate(BaseModel):
    name : Optional[str] = None
    age : Optional[int] = None
    email : Optional[EmailStr] = None
    favorite_subject : Optional[Subject] = None
    is_favorite : Optional[bool] = None
    advisor : Optional[TeacherCreate] = None

class MessageResponse(BaseModel):
    message: str


@app.get("/")
def home():
    return {"message": "Student Teacher API is running"}


# create teachers
@app.post("/teachers")
def create_teacher(teacher_data: TeacherCreate):
    teacher_id = len(teacher_db) + 1

    new_teacher = {
        "id": teacher_id,
        "name": teacher_data.name,
        "email": teacher_data.email,
        "subject": teacher_data.subject
    }

    teacher_db.append(new_teacher)

    return {
        "message": "Teacher created successfully",
        "teacher_saved": new_teacher
    }


# 🔹 GET /teachers/{id} → single teacher
@app.get("/teacher/{teacher_id}")
def get_single_teacher(teacher_id : int = Path(...)):

    for teacher_record in teacher_db:
        if teacher_record["id"] == teacher_id:
            return teacher_record
    
    return  HTTPException(status_code=400, detail="Teacher not Found!")


# Patch teacher by 
@app.patch("/update-teacher/{teacher_id}")
def update_teacher(teacher_id: int , update_data : TeacherUpdate):
    for teacher_record in teacher_db:
        if teacher_record["id"] == teacher_id:

            if update_data.name is not None:
                teacher_record["name"] = update_data.name
            
            if update_data.email is not None:
                teacher_record["email"] = update_data.email
            
            if update_data.subject is not None:
                teacher_record["subject"] = update_data.subject
            
            return{
                "message":"Teacher update",
                "teacher": teacher_record
                 }



# get all teachers
@app.get("/teachers")
def get_teachers():
    return {
        "total": len(teacher_db),
        "teacher": teacher_db
    }


# delete single teacher 
@app.get("delete-teacher/{teacher_id}")
def remove_teacher(teacher_id: int):

    for teacher_record in teacher_db:

        if teacher_record["id"] == teacher_id:

            teacher_db.remove(teacher_record)
            return{
                "message": "teacher delete!"
            }
    raise HTTPException(status_code=404, detail="techer not found!")


# create student
@app.post("/students")
def create_student(student_data: StudentCreate):
    student_id = len(student_db) + 1

    new_student = {
        "id": student_id,
        "name": student_data.name,
        "age": student_data.age,
        "email": student_data.email,
        "gender": student_data.gender,
        "favorite_subject": student_data.favorite_subject,
        "is_favorite": student_data.is_favorite,
        "address": student_data.address,
        "advisor": student_data.advisor
    }

    student_db.append(new_student)

    return {
        "message": "Student has been created",
        "student_saved": new_student
    }


# get students by filtering
@app.get("/students")
def get_students(
    subject_filter: Optional[Subject] = Query(None),
    favorite_filter: Optional[bool] = Query(None)
):
    filtered_students = []

    for student_record in student_db:
        match = True

        if subject_filter is not None:
            if student_record["favorite_subject"] != subject_filter:
                match = False

        if favorite_filter is not None:
            if student_record["is_favorite"] != favorite_filter:
                match = False

        if match:
            filtered_students.append(student_record)

    return {
        "total": len(filtered_students),
        "students": filtered_students
    }


# get single student by id
@app.get("/students/{student_id}")
def get_single_student(
    student_id: int = Path(..., description="Enter student ID")
):
    for student_record in student_db:
        if student_record["id"] == student_id:
            return {
                "message": "student found",
                "student": student_record
            }

    # throw error if not found
    raise HTTPException(status_code=404, detail="student not found")



# update student (patch)
@app.patch("/update-student/{student_id}")
def update_student(student_id: int, update_data: StudentUpdate):

    for student_record in student_db:
        if student_record["id"] == student_id:

            if update_data.name is not None:
                student_record["name"] = update_data.name
            
            if update_data.age is not None:
                student_record["age"] = update_data.age
            
            if update_data.email is not None:
                student_record["email"] = update_data.email

            if update_data.is_favorite is not None:
                student_record["is_favorite"] = update_data.is_favorite

            if update_data.favorite_subject is not None:
                student_record["favorite_subject"] = update_data.favorite_subject
            
            if update_data.advisor is not None:
                student_record["advisor"] = update_data.advisor

            return {
                "message": "Student updated successfully!",
                "updated_student": student_record
            }

    raise HTTPException(status_code=404, detail="Student not found!")


# delete student 
@app.delete("/delete-student/{student_id}")
def delete_student(student_id : int):
    for student_record in student_db:

        if student_record["id"] == student_id:
            student_record.remove(student_record)
            return{"message": "student deleted!"}
        
    raise HTTPException(status_code=404, detail="student not found!")


# check route union response 
@app.get("/check-student/{student_id}", response_model=Union[StudentCreate, MessageResponse])
def check_student(student_id: int):
    for student_record in student_db:
        if student_record["id"] == student_id:
            return student_id
    
    return {"message": "No student found"}

