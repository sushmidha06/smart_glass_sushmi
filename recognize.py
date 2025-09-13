import requests
import cv2
import numpy as np
import face_recognition
import os
import time
import pyttsx3

# ==============================
# ESP32-CAM Snapshot URL
# ==============================
CAM_URL = "http://10.35.45.162/capture"
KNOWN_FACES_DIR = "known_faces"

# ==============================
# Setup Text-to-Speech
# ==============================
engine = pyttsx3.init()
engine.setProperty("rate", 160)   # speaking speed
engine.setProperty("volume", 1.0) # max volume

last_spoken = ""   # To avoid repeating name continuously
speak_delay = 3    # seconds between speaking same name
last_time = 0

# ==============================
# Load known faces
# ==============================
print("[INFO] Loading known faces...")
known_face_encodings = []
known_face_names = []

for filename in os.listdir(KNOWN_FACES_DIR):
    if filename.endswith(".npy"):
        name = os.path.splitext(filename)[0]
        encoding = np.load(os.path.join(KNOWN_FACES_DIR, filename))
        known_face_encodings.append(encoding)
        known_face_names.append(name)
        print(f" - Loaded {name}")

# ==============================
# Start recognition loop
# ==============================
print("[INFO] Starting recognition... Press 'q' to quit.\n")

while True:
    try:
        # Fetch frame from ESP32-CAM
        response = requests.get(CAM_URL, timeout=5)
        if response.status_code != 200:
            print(f"[!] Failed to get frame, status={response.status_code}")
            continue

        img_array = np.frombuffer(response.content, np.uint8)
        frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

        if frame is None:
            print("[!] Failed to decode frame")
            continue

        # Convert to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Detect faces
        face_locations = face_recognition.face_locations(rgb_frame)
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

        # Match against known faces
        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            matches = face_recognition.compare_faces(known_face_encodings, face_encoding, tolerance=0.5)
            name = "Unknown"

            if True in matches:
                match_index = matches.index(True)
                name = known_face_names[match_index]

            # Draw box and label
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.putText(frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                        0.8, (0, 255, 0), 2)

            # Speak the name (only if new or after delay)
            current_time = time.time()
            if name != "Unknown" and (name != last_spoken or (current_time - last_time) > speak_delay):
                print(f"[VOICE] {name}")
                engine.say(f"Hello {name}")
                engine.runAndWait()
                last_spoken = name
                last_time = current_time

        # Show result
        cv2.imshow("Face Recognition", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("[*] Quitting recognition...")
            break

    except requests.RequestException as e:
        print(f"[!] Error fetching frame: {e}")
        time.sleep(1)

cv2.destroyAllWindows()