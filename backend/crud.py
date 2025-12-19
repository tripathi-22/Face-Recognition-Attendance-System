# backend/crud.py
from sqlalchemy.orm import Session
from .database import models
from . import schemas
from datetime import datetime, date, time as dtime

def get_student_by_id(db: Session, student_id: str):
    return db.query(models.Student).filter(models.Student.student_id == student_id).first()

def create_student(db: Session, student: schemas.StudentCreate):
    db_student = models.Student(
        student_id=student.student_id,
        name=student.name,
        roll_no=student.roll_no,
        class_name=student.class_name
    )
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student

def mark_attendance(db: Session, payload: schemas.AttendanceMark):
    # use provided date/time or server time
    if payload.date and payload.time:
        dd = datetime.strptime(payload.date, "%Y-%m-%d").date()
        tt = datetime.strptime(payload.time, "%H:%M:%S").time()
    else:
        now = datetime.now()
        dd = now.date()
        tt = now.time().replace(microsecond=0)

    att = models.Attendance(
        student_id=payload.student_id,
        date=dd,
        time=tt,
        source=payload.source
    )
    db.add(att)
    db.commit()
    db.refresh(att)
    return att

def get_attendance_by_date(db: Session, query_date: date):
    return db.query(models.Attendance).filter(models.Attendance.date == query_date).all()

def list_students(db: Session):
    return db.query(models.Student).all()

def get_attendance_range(db: Session, start_date: date, end_date: date):
    return db.query(models.Attendance)\
             .filter(models.Attendance.date >= start_date)\
             .filter(models.Attendance.date <= end_date)\
             .all()
