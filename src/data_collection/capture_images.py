# src/data_collection/capture_images.py
import cv2
import os
from pathlib import Path
from camera_utils import init_camera, read_frame, release_camera

# Make this base absolute so there is no ambiguity
PROJECT_ROOT = Path(__file__).resolve().parents[2]   # goes up from src/data_collection -> project root
DATASET_RAW = PROJECT_ROOT / "dataset" / "raw"

def capture_images(total_images=30):
    student_id = input("Enter Student ID to capture images: ").strip()
    if not student_id:
        print("[ERROR] Student ID cannot be empty.")
        return

    # student folder absolute
    student_folder = DATASET_RAW / student_id

    # create folder if not exists
    try:
        student_folder.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        print(f"[ERROR] Could not create folder {student_folder}: {e}")
        return

    print(f"[INFO] Saving images to: {student_folder}")
    cap = None
    try:
        cap = init_camera()
    except Exception as e:
        print(f"[ERROR] Camera init failed: {e}")
        return

    count = 0
    print("[INFO] Starting image capture. Press 'q' to quit early.")

    while True:
        try:
            frame = read_frame(cap)
        except Exception as e:
            print(f"[ERROR] Failed to read frame: {e}")
            break

        # optionally resize so images are consistent
        h, w = frame.shape[:2]
        if max(h, w) > 800:
            scale = 800.0 / max(h, w)
            frame = cv2.resize(frame, (int(w*scale), int(h*scale)))

        img_path = student_folder / f"{count}.jpg"
        success = cv2.imwrite(str(img_path), frame)
        if success:
            print(f"[SAVED] {img_path}")
        else:
            print(f"[FAILED] Could not write {img_path}")

        count += 1
        cv2.imshow(f"Capturing Images for {student_id} -- {count}/{total_images}", frame)

        if count >= total_images:
            print(f"[SUCCESS] Captured {total_images} images for {student_id}")
            break

        # allow quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("[INFO] Interrupted by user.")
            break

    release_camera(cap)
    print(f"[INFO] Done. Images stored in: {student_folder}")

if __name__ == "__main__":
    capture_images(total_images=30)
