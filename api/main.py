# STUDENT MANAGEMENT API
#
# How one request travels through this project:
#
#   Browser -> FastAPI (URL) -> Pydantic (checks data) -> Django ORM -> SQLite
#
# FastAPI handles the API. Django handles the database.


# ---------------------------------------------------------------
# STEP 1: Connect Django
# ---------------------------------------------------------------
# "python manage.py runserver" normally starts Django for us.
# Here we start the app with uvicorn, so we must start Django ourselves.

import os

import django

# Tell Django where its settings file is (config/settings.py).
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

# Load the settings and the installed apps.
django.setup()

# These imports must come AFTER django.setup().
# If you move the Student import above it, you get an error.
from django.db import IntegrityError
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr

from students.models import Student


# ---------------------------------------------------------------
# STEP 2: Create the FastAPI app
# ---------------------------------------------------------------
# "app" is the name used in the run command: uvicorn api.main:app

app = FastAPI(title="Student Management API")


# ---------------------------------------------------------------
# STEP 3: Pydantic schemas (the shape of the data in the API)
# ---------------------------------------------------------------
# Django model    = how data is stored in the DATABASE
# Pydantic schema = how data looks when it enters or leaves the API


class StudentCreate(BaseModel):
    """Data the user sends to ADD a student. Every field is required."""

    name: str
    email: EmailStr  # must look like a real email, e.g. arun@gmail.com
    age: int
    course: str


class StudentUpdate(BaseModel):
    """Data the user sends to UPDATE a student. Every field is optional."""

    # "str | None = None" means: text or nothing, and the default is nothing.
    name: str | None = None
    email: EmailStr | None = None
    age: int | None = None
    course: str | None = None


class StudentResponse(BaseModel):
    """Data we send BACK to the user."""

    id: int
    name: str
    email: str
    age: int
    course: str

    # Pydantic normally reads dictionaries: student["name"]
    # This lets it read Django objects too:  student.name
    model_config = {"from_attributes": True}


# ---------------------------------------------------------------
# STEP 4: A small helper function
# ---------------------------------------------------------------
# GET one, PATCH and DELETE all need to find a student by id.
# We write that code once here and reuse it.


def find_student(student_id: int):
    try:
        return Student.objects.get(id=student_id)
    except Student.DoesNotExist:
        # "raise" stops the function and sends this error to the user.
        # 404 = Not Found
        raise HTTPException(status_code=404, detail="Student not found")


# ---------------------------------------------------------------
# STEP 5: API endpoints (CRUD = Create, Read, Update, Delete)
# ---------------------------------------------------------------
# We use "def", not "async def", because Django ORM calls here are
# synchronous. Django raises an error if we call them in "async def".


# CREATE: add a new student
# 201 = Created
@app.post("/api/students/", response_model=StudentResponse, status_code=201)
def create_student(student: StudentCreate):
    # "student" is the JSON body. FastAPI has already checked it for us.
    # If the data is wrong, the user gets a 422 error and this code never runs.
    try:
        # model_dump() turns the Pydantic object into a dictionary.
        # ** unpacks it: create(name="Arun", email="arun@gmail.com", ...)
        return Student.objects.create(**student.model_dump())
    except IntegrityError:
        # The database refused, because email is unique in our model.
        # 400 = Bad Request
        raise HTTPException(status_code=400, detail="Email already exists")


# READ: get all students
@app.get("/api/students/", response_model=list[StudentResponse])
def get_students():
    # objects.all() gets every row from the table (Django ORM).
    # FastAPI turns each Student object into JSON using StudentResponse.
    return Student.objects.all()


# READ: get one student
# {student_id} in the URL becomes the function argument student_id.
# Example: /api/students/5 -> student_id = 5
@app.get("/api/students/{student_id}", response_model=StudentResponse)
def get_student(student_id: int):
    return find_student(student_id)


# UPDATE: change only some fields
# PATCH = update part of the data. PUT = replace all of the data.
@app.patch("/api/students/{student_id}", response_model=StudentResponse)
def update_student(student_id: int, student: StudentUpdate):
    existing_student = find_student(student_id)

    # exclude_none=True skips the fields that are empty (None).
    # User sends {"course": "Django"} -> data = {"course": "Django"}
    data = student.model_dump(exclude_none=True)

    # setattr(obj, "course", "Django") is the same as obj.course = "Django".
    # We use it because the field name is inside a variable.
    for field, value in data.items():
        setattr(existing_student, field, value)

    try:
        existing_student.save()  # nothing changes in the database until save()
    except IntegrityError:
        raise HTTPException(status_code=400, detail="Email already exists")

    return existing_student


# DELETE: remove a student
@app.delete("/api/students/{student_id}")
def delete_student(student_id: int):
    find_student(student_id).delete()
    return {"message": "Student deleted successfully"}
