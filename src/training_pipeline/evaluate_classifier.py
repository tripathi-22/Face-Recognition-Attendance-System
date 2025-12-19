# src/training_pipeline/evaluate_classifier.py
import numpy as np
import pickle
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split, StratifiedKFold
import seaborn as sns
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

EMB_PATH = Path("dataset/processed/embeddings.npy")
LABEL_PATH = Path("dataset/processed/labels.npy")
MODEL_PATH = Path("model/classifier/svm_model.pkl")
ENCODER_PATH = Path("model/classifier/label_encoder.pkl")

def load():
    X = np.load(EMB_PATH)
    y = np.load(LABEL_PATH)
    with open(ENCODER_PATH, "rb") as f:
        le = pickle.load(f)
    with open(MODEL_PATH, "rb") as f:
        clf = pickle.load(f)
    return X, y, le, clf

def basic_test(X, y, le, clf, test_size=0.2, random_state=42):
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, stratify=y, random_state=random_state)
    # If you want to retrain on train split and test, uncomment:
    # clf.fit(X_train, le.transform(y_train))
    y_pred = le.inverse_transform(clf.predict(X_test))
    acc = accuracy_score(y_test, y_pred)
    print(f"Top-1 accuracy on test split: {acc:.4f}\n")
    print("Classification report:\n")
    print(classification_report(y_test, y_pred, zero_division=0))
    return X_test, y_test, y_pred

def confusion_plot(y_true, y_pred, max_labels=30):
    labels = sorted(list(set(list(y_true) + list(y_pred))))
    if len(labels) > max_labels:
        print(f"Too many classes ({len(labels)}). Skipping confusion heatmap.")
        return
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    df = pd.DataFrame(cm, index=labels, columns=labels)
    plt.figure(figsize=(10,8))
    sns.heatmap(df, annot=True, fmt="d", cmap="Blues")
    plt.ylabel("True")
    plt.xlabel("Predicted")
    plt.title("Confusion Matrix")
    plt.tight_layout()
    plt.show()

def crossval_score(X, y, clf, folds=5):
    skf = StratifiedKFold(n_splits=folds, shuffle=True, random_state=42)
    accs = []
    for train_idx, test_idx in skf.split(X, y):
        clf.fit(X[train_idx], y[train_idx])
        pred = clf.predict(X[test_idx])
        accs.append((pred == y[test_idx]).mean())
    print(f"{folds}-fold CV accuracies: {accs}")
    print(f"Mean CV accuracy: {np.mean(accs):.4f}, std: {np.std(accs):.4f}")

if __name__ == "__main__":
    X, y, le, clf = load()
    # basic test (uses classifier as-is)
    X_test, y_test, y_pred = basic_test(X, y, le, clf)
    # confusion (only if small number of classes)
    confusion_plot(y_test, y_pred)
    # OPTIONAL: cross-validation (re-trains classifier in folds) - uses raw labels, not encoded
    print("\nRunning cross-validation (retraining SVM each fold) ...")
    crossval_score(X, y, clf, folds=5)
