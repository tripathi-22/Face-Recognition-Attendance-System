import cv2

def init_camera(camera_index=0):
    #Initialize webcam and set rotation

    cap=cv2.VideoCapture(camera_index)
    
    if cap is None:
        print("[ERROR] cap is None — camera could not be initialized at all.")
        return None
    
    if not cap.isOpened():
        raise Exception("[ERROR] Could not open camera.")
        return None
    
    print("[INFO] Camera initialised successfully.")
    cap.set(3,640)
    cap.set(4,480)
    return cap

def read_frame(cap):
    """
    Capture a single frame from webcam.
    """
    ret, frame = cap.read()
    if not ret:
        raise Exception("[ERROR] Failed to read frame from camera.")
    return frame


def release_camera(cap):
    """
    Release the webcam and close windows.
    """
    cap.release()
    cv2.destroyAllWindows()
    print("[INFO] Camera released and windows closed.")