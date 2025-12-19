# src/training_pipeline/create_embeddings.py

import os
import numpy as np
import cv2
from pathlib import Path
from keras_facenet import FaceNet

FACE_DIR = Path("dataset/processed/faces")
OUTPUT_EMB = Path("dataset/processed/embeddings.npy")
OUTPUT_LABELS = Path("dataset/processed/labels.npy")

def create_embeddings():
    print("[INFO] Loading FaceNet (via keras_facenet)...")
    embedder = FaceNet()   # Automatically loads pretrained weights

    embeddings = []
    labels = []

    print("[INFO] Generating embeddings...")

    for student_folder in FACE_DIR.iterdir():
        if not student_folder.is_dir():
            continue

        student_id = student_folder.name

        for img_path in student_folder.glob("*.jpg"):
            img = cv2.imread(str(img_path))
            if img is None:
                continue

            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

            # keras_facenet expects list of images
            emb = embedder.embeddings([img_rgb])[0]   # 512-D vector

            embeddings.append(emb)
            labels.append(student_id)

    embeddings = np.array(embeddings)
    labels = np.array(labels)

    np.save(OUTPUT_EMB, embeddings)
    np.save(OUTPUT_LABELS, labels)

    print("[SUCCESS] Embeddings created successfully!")
    print(f" - embeddings.npy shape: {embeddings.shape}")
    print(f" - labels.npy shape: {labels.shape}\n")


if __name__ == "__main__":
    create_embeddings()
