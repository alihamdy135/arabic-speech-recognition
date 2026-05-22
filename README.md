# Full-Stack Arabic Speech Recognition (ASR) Web Application

A professional, modular full-stack application for transcribing Arabic audio files using a custom trained PyTorch CNN + BiLSTM + CTC model. Built using a Flask REST API backend, Streamlit premium frontend, and SQLite database.

## 📁 Directory Structure
* **`backend/`**:
  * `api.py`: Flask API server exposing `POST /transcribe` and `GET /history` endpoints (CORS enabled).
  * `asr_engine.py`: ASR inference script containing the PyTorch model, mel spectrogram transforms, and greedy CTC decoder.
  * `database.py`: SQLite query helper functions for storing and fetching metadata.
  * `uploads/` *(created automatically)*: Directory for temporary storage of uploaded audio files.
* **`frontend/`**:
  * `app.py`: Streamlit dashboard with full Arabic Right-to-Left (RTL) formatting and vocal recordings.
* **`requirements.txt`**: External python dependencies.
* **`run_app.py`**: Unified launcher script to run both servers concurrently.

## 🚀 Quickstart

### 1. Install dependencies
```powershell
pip install -r requirements.txt
```

### 2. Run the application (Both servers simultaneously)
```powershell
python run_app.py
```
* **Web UI (Streamlit)**: Access at [http://127.0.0.1:8501](http://127.0.0.1:8501)
* **REST API (Flask)**: Access at [http://127.0.0.1:5000](http://127.0.0.1:5000)

Press `Ctrl+C` in your terminal to safely terminate both servers.

## 🧠 Model Weights Integration
To use your trained weights (`best_model.pt`) instead of the default high-fidelity Mock fallback:
1. Place your `best_model.pt` in the project root directory.
2. Install PyTorch & Torchaudio:
   ```powershell
   pip install torch torchaudio
   ```
The backend `asr_engine.py` singleton loader will automatically detect your local weights, load them on GPU/CPU, and perform real-time custom deep learning speech recognition.
