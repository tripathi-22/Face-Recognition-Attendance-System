# backend/main.py
from fastapi import FastAPI, Depends, HTTPException, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from .database.db_connection import SessionLocal, engine, Base
from . import crud, schemas
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.database.models import Student,Attendance
import os
from datetime import date, datetime, timedelta
import pandas as pd
from fastapi.responses import StreamingResponse
from .process_manager import start_realtime, stop_realtime
import subprocess
# create tables if not exist
Base.metadata.create_all(bind=engine)

API_KEY = os.getenv("API_KEY", "changeme")

app = FastAPI(title="Attendance API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change to your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Simple API key dependency
def require_api_key(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")

@app.post("/api/v1/students", dependencies=[Depends(require_api_key)])
def add_student(student: schemas.StudentCreate, db: Session = Depends(get_db)):
    existing = crud.get_student_by_id(db, student.student_id)
    if existing:
        raise HTTPException(status_code=400, detail="Student already exists")
    return crud.create_student(db, student)

@app.get("/api/v1/students", dependencies=[Depends(require_api_key)])
def get_students(db: Session = Depends(get_db)):
    return crud.list_students(db)

@app.post("/api/v1/attendance/mark", dependencies=[Depends(require_api_key)])
def mark_attendance(payload: schemas.AttendanceMark, db: Session = Depends(get_db)):
    # ensure student exists
    st = crud.get_student_by_id(db, payload.student_id)
    if not st:
        raise HTTPException(status_code=404, detail="Student not found")
    att = crud.mark_attendance(db, payload)
    return {"status": "ok", "attendance_id": att.id}

@app.get("/api/v1/attendance/today", dependencies=[Depends(require_api_key)])
def get_today(db: Session = Depends(get_db)):
    qdate = date.today()
    rows = crud.get_attendance_by_date(db, qdate)
    return rows

@app.get("/api/v1/attendance/daily", dependencies=[Depends(require_api_key)])
def attendance_daily(date: str, db: Session = Depends(get_db)):
    qdate = datetime.strptime(date, "%Y-%m-%d").date()
    rows = crud.get_attendance_by_date(db, qdate)
    return rows

@app.get("/api/v1/report/top", dependencies=[Depends(require_api_key)])
def report_top(db: Session = Depends(get_db)):
    rows = db.query(
        Attendance.student_id,
        Student.name,
        func.count(Attendance.id).label("total")
    ).join(Student, Student.student_id == Attendance.student_id)\
     .group_by(Attendance.student_id)\
     .order_by(func.count(Attendance.id).desc())\
     .all()

    result = []
    for r in rows:
        result.append({
            "student_id": r.student_id,
            "name": r.name,
            "attendance_count": r.count
        })

    return result


@app.get("/api/v1/report/daily", dependencies=[Depends(require_api_key)])
def report_daily(date_str: str, db: Session = Depends(get_db)):
    qdate = datetime.strptime(date_str, "%Y-%m-%d").date()
    rows = crud.get_attendance_by_date(db, qdate)
    # convert to DataFrame
    df = pd.DataFrame([{
        "student_id": r.student_id,
        "date": r.date.isoformat(),
        "time": r.time.strftime("%H:%M:%S"),
        "source": r.source
    } for r in rows])
    csv_stream = df.to_csv(index=False)
    return StreamingResponse(iter([csv_stream.encode()]), media_type="text/csv", headers={
        "Content-Disposition": f"attachment; filename=attendance_{date_str}.csv"
    })

@app.get("/api/v1/report/weekly", dependencies=[Depends(require_api_key)])
def report_weekly(db: Session = Depends(get_db)):
    today = date.today()
    week_start = today - timedelta(days=7)

    rows = crud.get_attendance_range(db, week_start, today)

    return [
        {
            "student_id": r.student_id,
            "date": r.date.isoformat(),
            "time": r.time.strftime("%H:%M:%S"),
            "source": r.source
        }
        for r in rows
    ]
@app.get("/api/v1/report/monthly", dependencies=[Depends(require_api_key)])
def report_monthly(db: Session = Depends(get_db)):
    today = date.today()
    month_start = today.replace(day=1)

    rows = crud.get_attendance_range(db, month_start, today)

    return [
        {
            "student_id": r.student_id,
            "date": r.date.isoformat(),
            "time": r.time.strftime("%H:%M:%S"),
            "source": r.source
        }
        for r in rows
    ]
@app.get("/api/v1/report/range", dependencies=[Depends(require_api_key)])
def report_range(start: str, end: str, db: Session = Depends(get_db)):
    start_date = datetime.strptime(start, "%Y-%m-%d").date()
    end_date = datetime.strptime(end, "%Y-%m-%d").date()

    rows = crud.get_attendance_range(db, start_date, end_date)

    return [
        {
            "student_id": r.student_id,
            "date": r.date.isoformat(),
            "time": r.time.strftime("%H:%M:%S"),
            "source": r.source
        }
        for r in rows
    ]

@app.post("/api/v1/realtime/start", dependencies=[Depends(require_api_key)])
def api_start_realtime():
    result = start_realtime()
    return {"status": result}

@app.post("/api/v1/realtime/stop", dependencies=[Depends(require_api_key)])
def api_stop_realtime():
    result = stop_realtime()
    return {"status": result}

@app.get("/")
def home():
    return {"message": "Attendance API is running"}
