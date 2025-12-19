# src/attendance_system/attendance_logic.py

import csv, os
from datetime import datetime
import requests
from dotenv import load_dotenv

# Load environment variables from backend/.env
ENV_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "backend", ".env")
load_dotenv(ENV_PATH)

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000/api/v1")
API_KEY = os.getenv("API_KEY")

ATTENDANCE_FILE = "attendance_logs/attendance.csv"


class AttendanceSystem:
    def __init__(self):
        self.marked = set()

        if not os.path.exists(ATTENDANCE_FILE):
            with open(ATTENDANCE_FILE, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["student_id", "time", "date", "synced"])


    def mark_attendance(self, student_id):
        """Save attendance locally + sync to backend"""
        
        if student_id in self.marked:
            return False

        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")
        date_str = now.strftime("%Y-%m-%d")

        # save to CSV
        with open(ATTENDANCE_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([student_id, time_str, date_str, "no"])

        self.marked.add(student_id)

        # ---- SEND TO BACKEND ----
        payload = {
            "student_id": student_id,
            "time": time_str,
            "date": date_str,
            "source": "camera"
        }

        headers = {
            "x-api-key": API_KEY
        }

        try:
            r = requests.post(f"{API_BASE}/attendance/mark", json=payload, headers=headers, timeout=5)

            if r.ok:
                print(f"[SYNC] attendance for {student_id} synced.")
            else:
                print(f"[SYNC] failed: {r.status_code} {r.text}")

        except Exception as e:
            print(f"[SYNC] exception: {e}")

        print(f"[ATTENDANCE] {student_id} marked PRESENT at {time_str}")
        return True
