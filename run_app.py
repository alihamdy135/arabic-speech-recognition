import subprocess
import sys
import os
import time
import signal

# Get the absolute root path of the project workspace
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

# Define commands for both services
flask_cmd = [sys.executable, os.path.join(ROOT_DIR, "backend", "api.py")]
streamlit_cmd = [
    sys.executable, "-m", "streamlit", "run", 
    os.path.join(ROOT_DIR, "frontend", "app.py"),
    "--server.port", "8501",
    "--server.address", "127.0.0.1"
]

def run_services():
    processes = []
    try:
        # 1. Start the Flask Backend REST API
        print("\n" + "="*80)
        print("Starting Full-Stack Arabic Speech Recognition Web Application...")
        print("="*80)
        
        print("\n[System] Launching Flask Backend REST API on http://127.0.0.1:5000 ...")
        flask_process = subprocess.Popen(
            flask_cmd,
            cwd=ROOT_DIR,
            stdout=None,  # Inherit stdout for clean real-time console printing
            stderr=None
        )
        processes.append(flask_process)
        
        # Give the Flask API server 2.5 seconds to bind to port 5000 and initialize the SQLite DB
        time.sleep(2.5)
        
        # Check if Flask crashed immediately
        if flask_process.poll() is not None:
            print("[System Error] Flask server failed to start. Please check the logs above.")
            return

        # 2. Start the Streamlit Frontend Web App
        print("\n[System] Launching Streamlit Frontend Web App on http://127.0.0.1:8501 ...")
        streamlit_process = subprocess.Popen(
            streamlit_cmd,
            cwd=ROOT_DIR,
            stdout=None,
            stderr=None
        )
        processes.append(streamlit_process)

        print("\n" + "="*80)
        print("Both services are running successfully!")
        print("Access the Web UI here:   http://127.0.0.1:8501")
        print("Access the Backend API:   http://127.0.0.1:5000")
        print("\nPress Ctrl+C to terminate both servers and clean up ports.")
        print("="*80 + "\n")

        # 3. Monitor the processes while running
        while True:
            # Check if any process has exited unexpectedly
            if flask_process.poll() is not None:
                print(f"\n[System Alert] Flask API server exited with code {flask_process.returncode}")
                break
            if streamlit_process.poll() is not None:
                print(f"\n[System Alert] Streamlit Frontend exited with code {streamlit_process.returncode}")
                break
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\n[System] Shutdown signal received. Terminating servers...")
    except Exception as e:
        print(f"\n[System Error] An unexpected error occurred: {e}")
    finally:
        # 4. Graceful Cleanup: Terminate both background processes on exit
        for p in processes:
            if p.poll() is None:  # If still running
                print(f"[System] Stopping subprocess with PID {p.pid}...")
                try:
                    # On Windows, taskkill or Popen.terminate works best
                    if os.name == 'nt':
                        subprocess.Popen(f"taskkill /F /T /PID {p.pid}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    else:
                        p.terminate()
                except Exception as e:
                    print(f"[System Warning] Error while terminating PID {p.pid}: {e}")
        
        print("\n[System] Clean shutdown completed. Both servers have been stopped.\n")

if __name__ == "__main__":
    run_services()
