import streamlit as st
import requests
import io
import os

# Bypass system proxies for local requests (e.g. 127.0.0.1)
os.environ["no_proxy"] = "*"

# Try to import the audio recorder
try:
    from audio_recorder_streamlit import audio_recorder
except ImportError:
    st.error("Missing dependency: 'audio-recorder-streamlit'. Please install it using pip.")

# Flask Backend API Base URL
BACKEND_URL = "http://127.0.0.1:5000"

# =====================================================================
# ── 1. PREMIUM PAGE SETUP AND RICH AESTHETICS CUSTOM CSS ─────────────
# =====================================================================

st.set_page_config(
    page_title="Arabic ASR System",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium styling for professional Slate/Cyan tech theme using (222831, 00ADB5, EEEEEE)
custom_css = """
<style>
    /* Import Premium Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@300;400;600;700&family=Outfit:wght@300;400;600;700&display=swap');
    
    /* Center title styling with premium gradient */
    .main-title {
        font-family: 'Cairo', 'Outfit', sans-serif;
        font-weight: 700;
        text-align: center;
        background: linear-gradient(90deg, #00ADB5, #222831);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        font-size: 2.8rem;
    }
    
    .subtitle {
        font-family: 'Cairo', sans-serif;
        text-align: center;
        color: #00ADB5;
        font-size: 1.1rem;
        margin-bottom: 2rem;
        font-weight: 600;
    }
    
    /* RTL container for Arabic Output */
    .arabic-output-card {
        direction: rtl;
        text-align: right;
        font-family: 'Cairo', sans-serif;
        font-size: 1.45rem;
        font-weight: 600;
        line-height: 2.2rem;
        background: rgba(0, 173, 181, 0.08); /* 8% opacity of #00ADB5 */
        padding: 1.8rem;
        border-radius: 12px;
        border-right: 6px solid #00ADB5;
        box-shadow: 0 4px 20px rgba(34, 40, 49, 0.08);
        margin: 1.5rem 0;
        color: #222831;
        transition: transform 0.2s ease-in-out;
    }
    
    .arabic-output-card:hover {
        transform: translateY(-2px);
        background: rgba(0, 173, 181, 0.12);
    }
    
    /* Timeline card in History */
    .history-card {
        direction: rtl;
        text-align: right;
        background: #FFFFFF; /* High-end white cards on off-white background */
        border: 1.5px solid #D6D6D6;
        padding: 1.2rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        transition: all 0.3s ease;
    }
    
    .history-card:hover {
        border-color: #00ADB5;
        background: rgba(0, 173, 181, 0.02);
    }
    
    .history-meta {
        font-size: 0.85rem;
        color: #00ADB5;
        margin-bottom: 0.5rem;
        direction: ltr;
        text-align: right;
        font-weight: 600;
    }
    
    .history-text {
        font-family: 'Cairo', sans-serif;
        font-size: 1.2rem;
        color: #222831;
    }
    
    /* Decorative status badges */
    .status-badge {
        background: rgba(0, 173, 181, 0.15);
        color: #00ADB5;
        padding: 4px 10px;
        border-radius: 50px;
        font-weight: 600;
        font-size: 0.8rem;
        display: inline-block;
    }
    
    .status-badge-offline {
        background: rgba(34, 40, 49, 0.1);
        color: #222831;
        padding: 4px 10px;
        border-radius: 50px;
        font-weight: 600;
        font-size: 0.8rem;
        display: inline-block;
    }
    
    /* Sidebar global text overrides for high-contrast light theme sidebar */
    [data-testid="stSidebar"] * {
        color: #222831 !important;
    }
    
    /* Code block readability within light sidebar */
    [data-testid="stSidebar"] code {
        background-color: rgba(0, 0, 0, 0.05) !important;
        color: #00ADB5 !important;
    }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# =====================================================================
# ── 2. SIDEBAR - SERVICE CONFIGURATION AND HEALTH CHECK ──────────────
# =====================================================================

st.sidebar.markdown("<h2 style='font-family:Cairo; margin-top:0;'>Control Panel</h2>", unsafe_allow_html=True)
st.sidebar.write("Configure and inspect the Arabic speech recognition service.")

# Check connection to Flask API
backend_online = False
try:
    health_resp = requests.get(BACKEND_URL, timeout=2)
    if health_resp.status_code == 200:
        backend_online = True
except Exception:
    backend_online = False

# Display Server Status Badge
if backend_online:
    st.sidebar.markdown("Backend Server: <span class='status-badge'>Online</span>", unsafe_allow_html=True)
    st.sidebar.info("ASR service is active. Ready to transcribe!")
else:
    st.sidebar.markdown("Backend Server: <span class='status-badge-offline'>Offline</span>", unsafe_allow_html=True)
    st.sidebar.warning("Cannot connect to Flask Backend on port 5000. Please launch the API server.")

st.sidebar.divider()
st.sidebar.markdown("<h4 style='font-family:Cairo;'>ASR Model Architecture</h4>", unsafe_allow_html=True)
st.sidebar.code("Whisper (Fine-Tuned)\nSample Rate: 16,000 Hz\nFramework: Transformers\nBackend: Librosa (Windows)")
st.sidebar.write("Fine-tuned locally on Arabic speech dataset (Faseeh).")

# =====================================================================
# ── 3. HEADER AND TITLE SECTION ──────────────────────────────────────
# =====================================================================

st.markdown("<h1 class='main-title'>Arabic Speech Recognition</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Deep learning speech-to-text platform designed for accurate Arabic audio transcription</p>", unsafe_allow_html=True)

# Main Application Tabs
tab_new, tab_history = st.tabs(["New Transcription", "Transcription History"])

# =====================================================================
# ── 4. TAB 1: NEW TRANSCRIPTION (UPLOAD & MICROPHONE RECORD) ─────────
# =====================================================================

with tab_new:
    st.markdown("<h3 style='font-family:Cairo;'>Step 1: Select Audio Source</h3>", unsafe_allow_html=True)
    
    # Selection of audio input source
    audio_source = st.radio(
        "Choose input method:",
        ("Upload Audio File", "Record from Microphone"),
        horizontal=True
    )
    
    audio_data = None
    audio_filename = "recorded_audio.wav"
    
    # ── Option A: Upload Audio File ──
    if audio_source == "Upload Audio File":
        uploaded_file = st.file_uploader(
            "Select an audio file (WAV, MP3, MPEG):",
            type=["wav", "mp3", "mpeg"],
            help="Please upload a clear Arabic voice recording"
        )
        if uploaded_file is not None:
            audio_data = uploaded_file.read()
            audio_filename = uploaded_file.name
            st.audio(audio_data, format=uploaded_file.type)
            st.success(f"File uploaded successfully: {audio_filename}")
            
    # ── Option B: Record Directly from Microphone ──
    else:
        st.write("Click on the microphone below to start and stop recording:")
        
        # Audio recorder component styled with red/slate theme
        audio_bytes = audio_recorder(
            text="Record",
            recording_color="#FF4B4B",
            neutral_color="#8892B0",
            icon_name="microphone",
            icon_size="2x"
        )
        
        if audio_bytes:
            audio_data = audio_bytes
            audio_filename = "mic_recording.wav"
            st.audio(audio_data, format="audio/wav")
            st.success("Microphone recording captured successfully!")
            
    st.divider()
    
    # ── Action: Click Transcribe Button ──
    st.markdown("<h3 style='font-family:Cairo;'>Step 2: Run Transcription</h3>", unsafe_allow_html=True)
    transcribe_btn = st.button("Transcribe", type="primary", disabled=not backend_online or audio_data is None)
    
    if not backend_online:
        st.warning("Please start the backend server to use the speech recognition features.")
    elif audio_data is None:
        st.info("Please upload an audio file or record your voice to start.")
        
    if transcribe_btn and audio_data is not None:
        with st.spinner("Processing audio and transcribing speech... Please wait."):
            try:
                # Prepare payload
                files = {"file": (audio_filename, io.BytesIO(audio_data), "audio/wav")}
                
                # Make POST Request to API
                response = requests.post(f"{BACKEND_URL}/transcribe", files=files)
                
                if response.status_code == 200:
                    result = response.json()
                    
                    if result.get("success"):
                        arabic_text = result.get("arabic_text", "")
                        
                        st.markdown("<h4 style='font-family:Cairo;'>Extracted Arabic Text (RTL):</h4>", unsafe_allow_html=True)
                        
                        # Display inside custom Arabic Right-to-Left Card
                        st.markdown(
                            f"<div class='arabic-output-card'>{arabic_text}</div>",
                            unsafe_allow_html=True
                        )
                        
                        # Copy-paste helpful block
                        st.text_area("Copy Extracted Text:", arabic_text, height=100)
                        
                        # Display response metadata
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Processed File", result.get("filename"))
                        with col2:
                            st.metric("Transaction ID", f"ID: {result.get('id')}")
                    else:
                        st.error(f"Processing failed: {result.get('error')}")
                else:
                    st.error(f"Server response failed. Status code: {response.status_code}")
                    
            except Exception as e:
                st.error(f"Connection error: {e}")

# =====================================================================
# ── 5. TAB 2: TRANSCRIPTION HISTORY TIMELINE ─────────────────────────
# =====================================================================

with tab_history:
    st.markdown("<h3 style='font-family:Cairo;'>Transcription History Log</h3>", unsafe_allow_html=True)
    st.write("Below is a complete record of all processed transcriptions saved in the SQLite database.")
    
    if st.button("Refresh History") or True:
        if not backend_online:
            st.error("Backend server is offline. Cannot fetch history logs.")
        else:
            with st.spinner("Fetching history records from SQLite..."):
                try:
                    # Make GET request to API /history
                    response = requests.get(f"{BACKEND_URL}/history")
                    
                    if response.status_code == 200:
                        result = response.json()
                        history = result.get("history", [])
                        
                        if not history:
                            st.info("The history log is currently empty. Start by transcribing your first audio!")
                        else:
                            st.success(f"Successfully loaded {len(history)} records.")
                            
                            # Clean Search filter for records
                            search_query = st.text_input("Search transcribed text or filenames:", "")
                            
                            # Render History Timeline cards in clean RTL layout
                            for item in history:
                                arabic_txt = item["arabic_text"]
                                filename = item["filename"]
                                timestamp = item["timestamp"]
                                record_id = item["id"]
                                
                                # Apply search filter
                                if search_query and search_query not in arabic_txt and search_query not in filename:
                                    continue
                                    
                                # Render Custom Premium HTML Card
                                card_html = f"""
                                <div class='history-card'>
                                    <div class='history-meta'>ID: {record_id} | File: {filename} | Date: {timestamp}</div>
                                    <div class='history-text'>{arabic_txt}</div>
                                </div>
                                """
                                st.markdown(card_html, unsafe_allow_html=True)
                                
                    else:
                        st.error(f"Failed to fetch history logs. Response code: {response.status_code}")
                        
                except Exception as e:
                    st.error(f"Error fetching history: {e}")
