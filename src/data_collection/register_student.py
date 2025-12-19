# src/data_collection/register_student.py

import os
import csv
from pathlib import Path

# Build absolute path to project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]   # goes up from src/data_collection to root

STUDENT_LIST = PROJECT_ROOT / "dataset" / "student_list.csv"
DATASET_RAW = PROJECT_ROOT / "dataset" / "raw"


def register_student():
    student_id = input("Enter Student ID: ").strip()
    name = input("Enter Student Name: ").strip()
    roll_no = input("Enter Roll No: ").strip()
    class_name = input("Enter Class/Division: ").strip()

    # Ensure dataset/raw exists
    DATASET_RAW.mkdir(parents=True, exist_ok=True)

    # Ensure student_list.csv exists
    if not STUDENT_LIST.exists():
        with open(STUDENT_LIST, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["student_id", "name", "roll_no", "class"])

    # Append new student
    with open(STUDENT_LIST, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([student_id, name, roll_no, class_name])

    # Create student's image folder
    student_folder = DATASET_RAW / student_id
    student_folder.mkdir(parents=True, exist_ok=True)

    print(f"[SUCCESS] Student {student_id} registered.")
    print(f"[INFO] CSV updated at: {STUDENT_LIST}")
    print(f"[INFO] Folder created: {student_folder}")


if __name__ == "__main__":
    register_student()
