# src/training_pipeline/detect_faces.py

import os
import cv2
from mtcnn import MTCNN
from pathlib import Path
import numpy as np

RAW_DIR = Path("dataset/raw")
PROCESSED_DIR = Path("dataset/processed/faces")

def ensure_dirs():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

def detect_faces():
    ensure_dirs()
    detector = MTCNN()

    print("[INFO] Starting face detection...")

    for student_folder in sorted(RAW_DIR.iterdir()):
        if not student_folder.is_dir():
            continue

        student_id = student_folder.name
        output_folder = PROCESSED_DIR / student_id
        output_folder.mkdir(parents=True, exist_ok=True)

        count = 0

        for img_path in student_folder.glob("*"):
            image = cv2.imread(str(img_path))

            if image is None:
                continue

            rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

            results = detector.detect_faces(rgb)
            if len(results) == 0:
                continue

            x, y, w, h = results[0]["box"]
            x, y = max(0, x), max(0, y)
            cropped_face = rgb[y:y + h, x:x + w]

            cropped_face = cv2.resize(cropped_face, (160, 160))
            cropped_face = cv2.cvtColor(cropped_face, cv2.COLOR_RGB2BGR)

            out_path = output_folder / f"{student_id}_{count}.jpg"
            cv2.imwrite(str(out_path), cropped_face)
            count += 1

        print(f"[INFO] Processed {count} images for student {student_id}")

    print("[SUCCESS] Face detection complete.\n")


if __name__ == "__main__":
    detect_faces()
