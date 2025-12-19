# backend/database/models.py
from sqlalchemy import Column, Integer, String, Date, Time, TIMESTAMP, ForeignKey
from sqlalchemy.sql import func
from .db_connection import Base

class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(200))
    roll_no = Column(String(100))
    class_name = Column(String(100))
    created_at = Column(TIMESTAMP, server_default=func.now())

class Attendance(Base):
    __tablename__ = "attendance"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(50), ForeignKey("students.student_id"), nullable=False)
    date = Column(Date, nullable=False)
    time = Column(Time, nullable=False)
    source = Column(String(100), default="camera")
    created_at = Column(TIMESTAMP, server_default=func.now())
