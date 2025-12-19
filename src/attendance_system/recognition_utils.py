# src/attendance_system/recognition_utils.py

import cv2
import numpy as np
import pickle
from keras_facenet import FaceNet

MODEL_PATH = "model/classifier/svm_model.pkl"
ENCODER_PATH = "model/classifier/label_encoder.pkl"

class Recognizer:
    def __init__(self):
        print("[INFO] Loading FaceNet embedder...")
        self.embedder = FaceNet()

        print("[INFO] Loading SVM classifier...")
        with open(MODEL_PATH, "rb") as f:
            self.model = pickle.load(f)

        print("[INFO] Loading label encoder...")
        with open(ENCODER_PATH, "rb") as f:
            self.encoder = pickle.load(f)

    def get_embedding(self, face):
        face_rgb = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)
        emb = self.embedder.embeddings([face_rgb])[0]
        return emb

    def predict(self, face):
        emb = self.get_embedding(face)
        emb = emb.reshape(1, -1)

        pred = self.model.predict(emb)[0]
        label = self.encoder.inverse_transform([pred])[0]

        proba = self.model.predict_proba(emb)[0][pred]

        return label, proba
