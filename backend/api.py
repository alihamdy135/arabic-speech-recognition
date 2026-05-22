import os
import time
import sys

# Configure UTF-8 encoding for standard output on Windows to support Arabic characters in console prints
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename

# Import local database and ASR engine modules
from database import init_db, insert_transcription, get_history
from asr_engine import run_asr_inference

# Create the Flask application
app = Flask(__name__)

# Enable Cross-Origin Resource Sharing (CORS) for all routes
CORS(app)

# Configuration for file uploads
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
ALLOWED_EXTENSIONS = {"wav", "mp3", "mpeg"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # Limit upload size to 16MB

# Ensure the upload folder exists on startup
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Check if the uploaded file has a permitted extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/", methods=["GET"])
def index():
    """Welcome and health-check endpoint."""
    return jsonify({
        "status": "healthy",
        "message": "Arabic Speech Recognition (ASR) REST API is running.",
        "endpoints": {
            "POST /transcribe": "Transcribes an uploaded audio file (.wav, .mp3)",
            "GET /history": "Retrieves all past transcriptions sorted by newest first"
        }
    }), 200

@app.route("/transcribe", methods=["POST"])
def transcribe_audio():
    """
    Endpoint: POST /transcribe
    Accepts: Audio file (form-data: 'file')
    Saves the file, runs the ASR inference, records details in the database, and returns JSON.
    """
    # 1. Validate if a file is present in the request
    if "file" not in request.files:
        return jsonify({"success": False, "error": "No file part in the request"}), 400
        
    uploaded_file = request.files["file"]
    
    if uploaded_file.filename == "":
        return jsonify({"success": False, "error": "No file selected for uploading"}), 400
        
    if not allowed_file(uploaded_file.filename):
        return jsonify({"success": False, "error": "Unsupported file format. Only .wav and .mp3 are allowed"}), 400

    try:
        # 2. Secure the filename and append a timestamp to prevent file collision
        original_filename = secure_filename(uploaded_file.filename)
        timestamp = int(time.time())
        saved_filename = f"{timestamp}_{original_filename}"
        audio_save_path = os.path.join(app.config["UPLOAD_FOLDER"], saved_filename)
        
        # Save the audio file temporarily on the server
        uploaded_file.save(audio_save_path)
        print(f"[API] Audio file temporarily saved to: {audio_save_path}")

        # 3. Call the ASR model inference engine (real model or fallback mock)
        transcribed_text = run_asr_inference(audio_save_path)
        
        # 4. Insert transcription record into the SQLite database
        new_row_id = insert_transcription(saved_filename, transcribed_text)

        # 5. Return JSON payload
        return jsonify({
            "success": True,
            "id": new_row_id,
            "filename": original_filename,
            "saved_filename": saved_filename,
            "arabic_text": transcribed_text,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }), 200

    except Exception as e:
        print(f"[API Error] Exception during /transcribe: {e}")
        return jsonify({"success": False, "error": f"Internal server error: {str(e)}"}), 500

@app.route("/history", methods=["GET"])
def fetch_history():
    """
    Endpoint: GET /history
    Retrieves all past transcriptions from SQLite, ordered by newest first.
    """
    try:
        history_records = get_history()
        return jsonify({
            "success": True,
            "count": len(history_records),
            "history": history_records
        }), 200
    except Exception as e:
        print(f"[API Error] Exception during /history: {e}")
        return jsonify({"success": False, "error": f"Failed to retrieve history: {str(e)}"}), 500

if __name__ == "__main__":
    # Initialize the database table if it doesn't exist
    init_db()
    
    # Run the Flask app on localhost, port 5000
    # Disable the auto-reloader (use_reloader=False) to prevent false-positive restarts
    # caused by standard library file accesses on Windows which trigger a ConnectionResetError.
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)
