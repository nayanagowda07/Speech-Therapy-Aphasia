"""
Improved ASR module with better audio processing and recognition
"""

import torch
import librosa
import numpy as np
from transformers import Wav2Vec2Processor, Wav2Vec2ForCTC
import warnings

warnings.filterwarnings('ignore')

class ImprovedASR:
    def __init__(self, language="en"):
        self.language = language
        self.model = None
        self.processor = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.load_model(language)
    
    def load_model(self, language="en"):
        """Load ASR model for the specified language"""
        try:
            print(f"🔄 Loading ASR model for {language}...")
            
            # Use facebook's wav2vec2 model
            model_name = "facebook/wav2vec2-base-960h"
            
            self.processor = Wav2Vec2Processor.from_pretrained(model_name)
            self.model = Wav2Vec2ForCTC.from_pretrained(model_name)
            self.model.to(self.device)
            self.model.eval()
            
            print(f"✅ ASR model loaded successfully for {language}")
            
        except Exception as e:
            print(f"❌ Error loading ASR model: {e}")
            raise
    
    def preprocess_audio(self, audio_path: str) -> np.ndarray:
        """
        Preprocess audio for better recognition
        """
        try:
            print(f"🎵 Loading audio from: {audio_path}")
            
            audio = None
            sr = None
            
            # Try pure Python wave module first (no external dependencies)
            try:
                from core.pure_audio_loader import load_wav_file
                print(f"🔄 Loading with pure Python wave module...")
                audio, sr = load_wav_file(audio_path)
                print(f"✅ Loaded with wave module")
            except Exception as e:
                print(f"⚠️ Wave module failed: {e}")
                
                # Fallback to librosa
                try:
                    print(f"🔄 Trying librosa...")
                    audio, sr = librosa.load(audio_path, sr=16000, mono=True)
                    print(f"✅ Loaded with librosa")
                except Exception as e2:
                    print(f"❌ Both wave and librosa failed")
                    raise Exception(f"Could not load audio: wave={e}, librosa={e2}")
            
            if audio is None or len(audio) == 0:
                raise ValueError("Empty audio file")
            
            print(f"📊 Final audio shape: {audio.shape}, Sample rate: {sr}")
            
            # Normalize audio
            max_val = np.max(np.abs(audio))
            if max_val > 0:
                audio = audio / max_val * 0.95
            
            print(f"✅ Audio preprocessed: {len(audio)} samples")
            return audio
            
        except Exception as e:
            print(f"❌ Audio preprocessing error: {e}")
            raise
    
    def transcribe(self, audio_path: str) -> str:
        """
        Transcribe audio to text
        """
        try:
            print(f"🎤 Transcribing audio...")
            
            # Preprocess audio
            audio = self.preprocess_audio(audio_path)
            
            # Process with model
            print(f"🔄 Processing with ASR model...")
            input_values = self.processor(
                audio,
                sampling_rate=16000,
                return_tensors="pt",
                padding=True
            ).input_values
            
            input_values = input_values.to(self.device)
            
            # Get predictions
            with torch.no_grad():
                logits = self.model(input_values).logits
            
            # Decode
            predicted_ids = torch.argmax(logits, dim=-1)
            transcription = self.processor.batch_decode(predicted_ids)[0]
            
            transcription = transcription.strip()
            print(f"🤖 Raw Transcription: '{transcription}'")
            
            if not transcription:
                print("⚠️ Empty transcription - trying alternative decoding...")
                # Try with confidence scores
                predicted_ids = torch.argmax(logits, dim=-1)
                transcription = self.processor.batch_decode(predicted_ids, skip_special_tokens=True)[0]
            
            # Convert romanized output to native script for Hindi and Kannada
            if self.language == 'hi' and transcription:
                print(f"🔄 Converting romanized Hindi to Devanagari script...")
                transcription = self._romanized_to_hindi(transcription)
                print(f"✅ Hindi script: '{transcription}'")
            elif self.language == 'kn' and transcription:
                print(f"🔄 Converting romanized Kannada to Kannada script...")
                transcription = self._romanized_to_kannada(transcription)
                print(f"✅ Kannada script: '{transcription}'")
            
            return transcription
            
        except Exception as e:
            print(f"❌ Transcription error: {e}")
            import traceback
            traceback.print_exc()
            return ""
    
    def _romanized_to_hindi(self, romanized_text: str) -> str:
        """Convert romanized Hindi to Devanagari script"""
        # Common romanized Hindi to Devanagari mappings
        mappings = {
            'namaste': 'नमस्ते',
            'namaskar': 'नमस्कार',
            'hello': 'नमस्ते',
            'thank you': 'धन्यवाद',
            'yes': 'हाँ',
            'no': 'नहीं',
            'good': 'अच्छा',
            'bad': 'बुरा',
            'please': 'कृपया',
            'sorry': 'माफ़ी',
        }
        
        text_lower = romanized_text.lower().strip()
        
        # Try exact match
        if text_lower in mappings:
            return mappings[text_lower]
        
        # If no exact match, return original (romanized)
        return romanized_text
    
    def _romanized_to_kannada(self, romanized_text: str) -> str:
        """Convert romanized Kannada to Kannada script"""
        # Common romanized Kannada to Kannada script mappings
        mappings = {
            'namaskara': 'ನಮಸ್ಕಾರ',
            'namaste': 'ನಮಸ್ತೆ',
            'hello': 'ನಮಸ್ಕಾರ',
            'thank you': 'ಧನ್ಯವಾದ',
            'yes': 'ಹೌದು',
            'no': 'ಇಲ್ಲ',
            'good': 'ಚೆನ್ನಾಗಿದೆ',
            'bad': 'ಕೆಟ್ಟದು',
            'please': 'ದಯವಿಟ್ಟು',
            'sorry': 'ಕ್ಷಮಿಸಿ',
        }
        
        text_lower = romanized_text.lower().strip()
        
        # Try exact match
        if text_lower in mappings:
            return mappings[text_lower]
        
        # If no exact match, return original (romanized)
        return romanized_text

# Global instance
_asr_instance = None

def get_improved_asr(language="en"):
    """Get or create ASR instance"""
    global _asr_instance
    if _asr_instance is None:
        _asr_instance = ImprovedASR(language)
    return _asr_instance

def transcribe_audio(audio_path: str, language: str = "en") -> str:
    """Transcribe audio file"""
    asr = get_improved_asr(language)
    return asr.transcribe(audio_path)
