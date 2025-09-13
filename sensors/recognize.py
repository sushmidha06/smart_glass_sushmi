import requests
import numpy as np
import face_recognition
import os

# ==============================
# ESP32-CAM Snapshot URL
# ==============================
CAM_URL = "http://10.243.137.162/capture"  

# ==============================
# Load known faces once
# ==============================
KNOWN_FACES_DIR = "/home/pi/flask/data/known_faces"
known_face_encodings = []
known_face_names = []

print("[INFO] Loading known faces...")
for filename in os.listdir(KNOWN_FACES_DIR):
    if filename.endswith(".npy"):
        name = os.path.splitext(filename)[0]
        encoding = np.load(os.path.join(KNOWN_FACES_DIR, filename))
        known_face_encodings.append(encoding)
        known_face_names.append(name)
        print(f" - Loaded {name}")

def recognize_face():
    """
    Capture one frame from ESP32-CAM and return recognition result as dict.
    """
    try:
        # Fetch frame
        response = requests.get(CAM_URL, timeout=5)
        if response.status_code != 200:
            return {"error": f"Failed to fetch frame: {response.status_code}"}

        img_array = np.frombuffer(response.content, np.uint8)
        import cv2
        frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

        if frame is None:
            return {"error": "Failed to decode frame"}

        #
