import requests
import cv2
import numpy as np
import face_recognition
import os
import time

# ==============================
# ESP32-CAM Settings
# ==============================
CAM_URL = "http://10.243.137.162/capture"

# Directory for saving known faces
KNOWN_FACES_DIR = "/home/pi/flask/data/known_faces"
os.makedirs(KNOWN_FACES_DIR, exist_ok=True)

def register_face(name="PersonX"):
    """
    Capture one frame from ESP32-CAM, extract face encoding,
    save it as .npy, and return JSON result.
    """
    try:
        # Fetch frame
        response = requests.get(CAM_URL, timeout=5)
        if response.status_code != 200:
            return {"error": f"Failed to get frame (status={response.status_code})"}

        # Convert response bytes ? OpenCV image
        img_array = np.frombuffer(response.content, np.uint8)
        frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        if frame is None:
            return {"error": "Failed to decode frame"}

        # Convert BGR ? RGB for face_recognition
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Detect faces
        face_locations = face_recognition.face_locations(rgb_frame)
        if not face_locations:
            return {"error": "No face detected, please try again"}

        # Extract encoding of first face
        face_encoding = face_recognition.face_encodings(rgb_frame, face_locations)[0]

        # Save encoding as .npy file
        save_path = os.path.join(KNOWN_FACES_DIR, f"{name}.npy")
        np.save(save_path, face_encoding)

        return {
            "status": "success",
            "name": name,
            "file_saved": save_path
        }

    except Exception as e:
        return {"error": str(e)}

# For standalone testing
if __name__ == "__main__":
    print("Testing face registration...")
    print(register_face("TestPerson"))
