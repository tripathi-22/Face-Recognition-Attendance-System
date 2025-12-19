# src/training_pipeline/evaluate_verification.py
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.metrics import roc_curve, auc
import matplotlib.pyplot as plt
from itertools import combinations
from collections import defaultdict
from pathlib import Path
from math import sqrt

EMB_PATH = Path("dataset/processed/embeddings.npy")
LABEL_PATH = Path("dataset/processed/labels.npy")

def load():
    X = np.load(EMB_PATH)
    y = np.load(LABEL_PATH)
    return X, y

def build_pairs(X, y, n_neg_per_pos=1):
    # Build positive pairs (same label) and negative pairs (different labels)
    label_idx = defaultdict(list)
    for idx, label in enumerate(y):
        label_idx[label].append(idx)

    pos_pairs = []
    for label, idxs in label_idx.items():
        if len(idxs) < 2:
            continue
        for a, b in combinations(idxs, 2):
            pos_pairs.append((a, b))

    neg_pairs = []
    labels = list(label_idx.keys())
    # sample negatives randomly proportional to positives
    import random
    for _ in range(len(pos_pairs) * n_neg_per_pos):
        a_label = random.choice(labels)
        b_label = random.choice(labels)
        while b_label == a_label:
            b_label = random.choice(labels)
        a = random.choice(label_idx[a_label])
        b = random.choice(label_idx[b_label])
        neg_pairs.append((a, b))

    pairs = pos_pairs + neg_pairs
    pair_labels = [1]*len(pos_pairs) + [0]*len(neg_pairs)
    return pairs, pair_labels

def evaluate_verification(X, y):
    pairs, pair_labels = build_pairs(X, y, n_neg_per_pos=1)
    sims = []
    for (i, j) in pairs:
        a = X[i].reshape(1, -1)
        b = X[j].reshape(1, -1)
        sim = cosine_similarity(a, b)[0][0]
        sims.append(sim)

    fpr, tpr, thresholds = roc_curve(pair_labels, sims)
    roc_auc = auc(fpr, tpr)
    print(f"AUC: {roc_auc:.4f}")

    # Plot ROC
    plt.plot(fpr, tpr, label=f"AUC = {roc_auc:.4f}")
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.title("ROC - Verification")
    plt.legend()
    plt.grid()
    plt.show()

    # Compute EER (approx)
    fnr = 1 - tpr
    eer_threshold = thresholds[np.nanargmin(np.absolute((fnr - fpr)))]
    eer = fpr[np.nanargmin(np.absolute((fnr - fpr)))]
    print(f"EER: {eer:.4f} at threshold {eer_threshold:.4f}")

if __name__ == "__main__":
    X, y = load()
    evaluate_verification(X, y)
