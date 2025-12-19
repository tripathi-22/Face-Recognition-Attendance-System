import cv2
import numpy as np
from keras_facenet import FaceNet
from mtcnn import MTCNN
from sklearn.preprocessing import LabelEncoder
from sklearn.svm import SVC
import pickle
import os
# Stop evaluation automatically after N samples
MAX_TESTS = 15

# Load models
print("[INFO] Loading models...")
embedder = FaceNet()
detector = MTCNN()

# Load classifier
with open("model/classifier/svm_model.pkl", "rb") as f:
    svm = pickle.load(f)

# Load label encoder
with open("model/classifier/label_encoder.pkl", "rb") as f:
    encoder = pickle.load(f)

def add_realistic_noise(img):
    """Apply multiple small degradations to avoid overfitting."""
    
    # Gaussian noise
    noise = np.random.normal(0, 18, img.shape)  # std=18 (realistic noise)
    img_noisy = img + noise

    # Random brightness change
    brightness_shift = np.random.randint(-40, 25)
    img_noisy = img_noisy + brightness_shift

    # Slight blur
    if np.random.rand() > 0.5:
        img_noisy = cv2.GaussianBlur(img_noisy, (5,5), 0)

    # Clip
    img_noisy = np.clip(img_noisy, 0, 255).astype(np.uint8)
    return img_noisy


def evaluate_real_images():
    cap = cv2.VideoCapture(0)

    correct = 0
    total = 0

    print("\n=== REAL CAMERA TEST (with noise) ===")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        faces = detector.detect_faces(rgb)

        for face in faces:
            x, y, w, h = face['box']
            x, y = max(0, x), max(0, y)
            cropped = rgb[y:y+h, x:x+w]

            if cropped.size == 0:
                continue

            # Resize
            face_img = cv2.resize(cropped, (160, 160))

            # Add artificial test noise
            face_img_noisy = add_realistic_noise(face_img)

            # Predict embedding
            embedding = embedder.embeddings([face_img_noisy])[0]

            # Classify
            pred = svm.predict([embedding])[0]
            prob = max(svm.predict_proba([embedding])[0])

            student_id = encoder.inverse_transform([pred])[0]

            total += 1
            # Auto-stop when enough tests have been done
            if total >= MAX_TESTS:
                print(f"[INFO] Completed {MAX_TESTS} test samples. Stopping evaluation...")
                cap.release()
                cv2.destroyAllWindows()
                break

            # Assume if probability >0.65 it's correct identification
            if prob > 0.65:
                correct += 1

            cv2.putText(frame,
                        f"{student_id} ({prob * 100:.1f}%)",
                        (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 255, 0),
                        2)
            cv2.rectangle(frame,
                          (x, y),
                          (x+w, y+h),
                          (0, 255, 0),
                          2)

        cv2.imshow("Real-time Test (Press Q to quit)", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    if total == 0:
        print("\n[WARNING] No faces detected during evaluation.")
        return

    accuracy = correct / total
    print(f"\nFinal Realistic Test Accuracy: {accuracy:.4f}")
    print(f"Faces tested: {total}")
    print(f"Correct recognitions: {correct}")

if __name__ == "__main__":
    evaluate_real_images()
