import os
import random
import sys
import torch
import torchaudio

# Configure UTF-8 encoding for standard output on Windows to support Arabic characters in console prints
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

from transformers import WhisperProcessor, WhisperForConditionalGeneration

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "results (4)", "whisper-arabic-final")

class ASRModelCache:
    """Singleton to cache loaded model and processor in memory to avoid reload costs."""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ASRModelCache, cls).__new__(cls)
            cls._instance.model = None
            cls._instance.processor = None
            cls._instance.device = None
            cls._instance.loaded = False
        return cls._instance

    def load_model(self):
        """Attempts to load Whisper model and processor from disk."""
        if self.loaded:
            return True

        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"تعذر العثور على الموديل في المسار: {MODEL_PATH}")

        try:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            print(f"[ASR Engine] Loading Whisper model on device: {self.device}")
            
            # Load processor and model
            self.processor = WhisperProcessor.from_pretrained(MODEL_PATH)
            self.model = WhisperForConditionalGeneration.from_pretrained(MODEL_PATH).to(self.device)
            self.model.eval()
            
            self.loaded = True
            print(f"[ASR Engine] Whisper model successfully loaded from: {MODEL_PATH}")
            return True

        except Exception as e:
            raise RuntimeError(f"حدث خطأ أثناء تحميل الموديل: {e}")

# Initialize the model cache
_asr_cache = ASRModelCache()


def run_asr_inference(audio_path):
    """
    Accepts the path to a saved WAV or MP3 audio file, runs ASR inference,
    and returns the Arabic text transcription.
    
    Args:
        audio_path (str): Absolute file path to the audio file.
        
    Returns:
        str: Transcribed Arabic text.
    """
    # 1. Load the PyTorch ASR Model (raises exception if fails)
    _asr_cache.load_model()
    
    # 2. Run real inference
    try:
        # A. Audio Loading & Resampling using librosa
        import librosa
        audio_array, sr = librosa.load(audio_path, sr=16000)
        
        # B. Processing
        input_features = _asr_cache.processor(
            audio_array, sampling_rate=sr, return_tensors="pt"
        ).input_features.to(_asr_cache.device)
        
        # C. Generate Token Ids
        with torch.no_grad():
            predicted_ids = _asr_cache.model.generate(
                input_features,
                language="arabic",
                task="transcribe"
            )
        
        # D. Decode
        transcription = _asr_cache.processor.batch_decode(predicted_ids, skip_special_tokens=True)[0]
        
        if not transcription.strip():
            raise ValueError("لم يتمكن الموديل من استخراج أي نص من هذا الصوت. تأكد من جودة الملف الصوتي.")
            
        print(f"[ASR Inference] Success. Transcription: {transcription}")
        return transcription
            
    except Exception as e:
        raise RuntimeError(f"فشل الموديل في تحليل الملف الصوتي: {e}")

if __name__ == "__main__":
    # Test script locally
    print("ASR Engine Test Initialization...")
    model_loaded = _asr_cache.load_model()
    print(f"Model loaded: {model_loaded}")
    
    # Run test mock
    if os.path.exists("test.wav"):
        test_result = run_asr_inference("test.wav")
        print(f"Test Transcription Result: {test_result}")
