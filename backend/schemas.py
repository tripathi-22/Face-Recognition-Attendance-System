# backend/schemas.py
from pydantic import BaseModel
from typing import Optional
from datetime import date, time, datetime

class StudentCreate(BaseModel):
    student_id: str
    name: Optional[str] = None
    roll_no: Optional[str] = None
    class_name: Optional[str] = None

class AttendanceMark(BaseModel):
    student_id: str
    time: Optional[str] = None  # "HH:MM:SS" or leave blank to use server time
    date: Optional[str] = None  # "YYYY-MM-DD"
    source: Optional[str] = "camera"
