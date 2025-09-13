from flask import Flask, jsonify, request
from sensors import fall_detection, gps_reader, recognize, register

app = Flask(__name__)

# ---------------- GPS ----------------
@app.route("/gps", methods=["GET"])
def gps_route():
    data = gps_reader.get_gps_data()
    return jsonify(data)

# ---------------- Fall Detection ----------------
@app.route("/fall", methods=["GET"])
def fall_route():
    data = fall_detection.get_fall_status()
    return jsonify(data)

# ---------------- Face Recognition ----------------
@app.route("/face", methods=["GET"])
def face_route():
    data = recognize.recognize_face()
    return jsonify(data)

# ---------------- Register Face ----------------
@app.route("/register", methods=["POST"])
def register_route():
    content = request.get_json()
    if not content or "name" not in content:
        return jsonify({"error": "Please provide a name in JSON body"}), 400
    name = content["name"]
    data = register.register_face(name)
    return jsonify(data)

# ---------------- Main ----------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
