# src/training_pipeline/train_models.py

import numpy as np
import pickle
from sklearn.svm import SVC
from sklearn.preprocessing import LabelEncoder
from pathlib import Path

EMB_PATH = Path("dataset/processed/embeddings.npy")
LABEL_PATH = Path("dataset/processed/labels.npy")

OUTPUT_MODEL = Path("model/classifier/svm_model.pkl")
OUTPUT_ENCODER = Path("model/classifier/label_encoder.pkl")

def train_model():
    print("[INFO] Loading embeddings...")
    embeddings = np.load(EMB_PATH)
    labels = np.load(LABEL_PATH)

    print(f"[INFO] Embedding size: {embeddings.shape[1]} (should be 512)")

    print("[INFO] Encoding labels...")
    encoder = LabelEncoder()
    y = encoder.fit_transform(labels)

    print("[INFO] Training SVM classifier...")
    svm = SVC(kernel="linear", probability=True)
    svm.fit(embeddings, y)

    with open(OUTPUT_MODEL, "wb") as file:
        pickle.dump(svm, file)

    with open(OUTPUT_ENCODER, "wb") as file:
        pickle.dump(encoder, file)

    print("[SUCCESS] Model trained and saved:")
    print(f" - {OUTPUT_MODEL}")
    print(f" - {OUTPUT_ENCODER}\n")


if __name__ == "__main__":
    train_model()
