import os
import numpy as np
from keras_facenet import FaceNet
from mtcnn import MTCNN
import cv2

TEST_DIR = "dataset/test/"
OUT_EMB = "dataset/processed/test_embeddings.npy"
OUT_LABELS = "dataset/processed/test_labels.npy"

embedder = FaceNet()
detector = MTCNN()

def extract_face(img):
    detections = detector.detect_faces(img)
    if len(detections) == 0:
        return None
    x, y, w, h = detections[0]['box']
    x, y = max(0, x), max(0, y)
    face = img[y:y+h, x:x+w]
    try:
        face = cv2.resize(face, (160, 160))
        return face
    except:
        return None

def process_test_images():
    embeddings = []
    labels = []

    for student_id in os.listdir(TEST_DIR):
        folder = os.path.join(TEST_DIR, student_id)
        if not os.path.isdir(folder):
            continue
        
        for img_name in os.listdir(folder):
            img_path = os.path.join(folder, img_name)
            img = cv2.imread(img_path)
            if img is None:
                continue
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

            face = extract_face(rgb)
            if face is None:
                continue

            emb = embedder.embeddings([face])[0]
            embeddings.append(emb)
            labels.append(student_id)

    embeddings = np.array(embeddings)
    labels = np.array(labels)

    np.save(OUT_EMB, embeddings)
    np.save(OUT_LABELS, labels)

    print("[SUCCESS] Test embeddings created:")
    print("Embeddings shape:", embeddings.shape)
    print("Labels shape:", labels.shape)

if __name__ == "__main__":
    process_test_images()
