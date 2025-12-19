import os
import csv

RAW_DIR = "dataset/raw/"
STUDENT_LIST = "dataset/student_list.csv"

def load_existing_students():
    students = set()
    with open(STUDENT_LIST, "r") as file:
        reader = csv.reader(file)
        next(reader)  # skip header
        for row in reader:
            if row:
                students.add(row[0])  # student_id
    return students

def auto_add_students():
    print("\n=== AUTO-ADD STUDENTS FROM RAW FOLDERS ===")

    # Load current CSV entries
    existing_students = load_existing_students()

    # Scan folders inside raw/
    raw_folders = [name for name in os.listdir(RAW_DIR) 
                   if os.path.isdir(os.path.join(RAW_DIR, name))]

    new_entries = []

    for folder in raw_folders:
        if folder not in existing_students:
            print(f"[INFO] Adding missing student ID: {folder}")
            new_entries.append([folder, f"Unknown_{folder}", "0", "0"])

    # Append new entries to CSV
    if new_entries:
        with open(STUDENT_LIST, "a", newline="") as file:
            writer = csv.writer(file)
            writer.writerows(new_entries)
        print("[SUCCESS] Added missing students to student_list.csv")
    else:
        print("[INFO] No missing students found.")

    print("Done.\n")

if __name__ == "__main__":
    auto_add_students()
