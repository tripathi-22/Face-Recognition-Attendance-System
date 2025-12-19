# src/attendance_system/real_time_attendance.py

import cv2
from mtcnn import MTCNN
from recognition_utils import Recognizer
from attendance_logic import AttendanceSystem
import os
import requests

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'


def send_attendance(student_id):
    """Send recognized student ID to backend API"""
    url = "http://127.0.0.1:8000/api/v1/attendance/mark"
    payload = {"student_id": student_id}
    headers = {
        "x-api-key": "lhfep99928h"   # <-- your API key from backend/.env
    }

    try:
        res = requests.post(url, json=payload, headers=headers)
        print("[API RESPONSE]", res.json())
    except Exception as e:
        print("[API ERROR]", e)


def show_final_screen(frame):
    """Show static 'Attendance Recorded' message until user presses Q"""
    while True:
        cv2.putText(frame, "Attendance Recorded", (50, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.8, (0, 255, 0), 4)

        cv2.imshow("Attendance System", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break


def start_attendance():
    print("[INFO] Starting Real-Time Attendance System...")

    cap = cv2.VideoCapture(0)
    detector = MTCNN()
    recognizer = Recognizer()
    attendance = AttendanceSystem()

    recognized_once = False   # Stop after marking

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[ERROR] Failed to grab frame.")
            break

        if recognized_once:
            show_final_screen(frame)
            break

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        faces = detector.detect_faces(rgb)

        for face in faces:
            x, y, w, h = face['box']
            x, y = max(0, x), max(0, y)
            cropped = frame[y:y + h, x:x + w]

            if cropped.size == 0:
                continue

            student_id, proba = recognizer.predict(cropped)
            print("Detected ID: ",student_id,"confidence:", proba)
            if proba > 0.60:
                print("match found")
                attendance.mark_attendance(student_id)
                #send_attendance(student_id)   # <-- API call
                recognized_once = True

                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.putText(frame, f"{student_id} ({proba * 100:.1f}%)",
                            (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX,
                            0.8, (0, 255, 0), 2)

        cv2.imshow("Attendance System", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    start_attendance()
