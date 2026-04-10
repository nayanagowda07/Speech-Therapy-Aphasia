"""
Pure Python audio loading without external dependencies
Uses wave module for WAV files and scipy for audio processing
"""

import wave
import numpy as np
from scipy import signal
import io

def load_wav_file(file_path: str) -> tuple:
    """
    Load WAV file using pure Python wave module
    
    Returns:
        (audio_data, sample_rate)
    """
    try:
        print(f"🎵 Loading WAV with wave module: {file_path}")
        
        with wave.open(file_path, 'rb') as wav_file:
            # Get audio parameters
            n_channels = wav_file.getnchannels()
            sample_width = wav_file.getsampwidth()
            frame_rate = wav_file.getframerate()
            n_frames = wav_file.getnframes()
            
            print(f"📊 Channels: {n_channels}, Sample width: {sample_width}, Rate: {frame_rate}, Frames: {n_frames}")
            
            # Read audio data
            audio_data = wav_file.readframes(n_frames)
            
            # Convert byte data to numpy array
            audio_array = np.frombuffer(audio_data, dtype=np.int16)
            
            # Reshape if stereo
            if n_channels == 2:
                audio_array = audio_array.reshape(-1, 2)
                # Convert to mono by averaging channels
                audio_array = np.mean(audio_array, axis=1)
            
            # Convert to float32 and normalize
            audio_float = audio_array.astype(np.float32) / 32768.0
            
            # Resample to 16kHz if needed
            if frame_rate != 16000:
                print(f"🔄 Resampling from {frame_rate} to 16000...")
                num_samples = int(len(audio_float) * 16000 / frame_rate)
                audio_float = signal.resample(audio_float, num_samples)
                frame_rate = 16000
            
            print(f"✅ Loaded WAV: {len(audio_float)} samples at {frame_rate}Hz")
            return audio_float, frame_rate
            
    except Exception as e:
        print(f"❌ WAV loading failed: {e}")
        raise

def load_audio_bytes(audio_bytes: bytes) -> tuple:
    """
    Load audio from bytes (WAV format)
    
    Returns:
        (audio_data, sample_rate)
    """
    try:
        print(f"🎵 Loading audio from bytes: {len(audio_bytes)} bytes")
        
        # Create BytesIO object
        audio_io = io.BytesIO(audio_bytes)
        
        # Try to load as WAV
        with wave.open(audio_io, 'rb') as wav_file:
            # Get audio parameters
            n_channels = wav_file.getnchannels()
            sample_width = wav_file.getsampwidth()
            frame_rate = wav_file.getframerate()
            n_frames = wav_file.getnframes()
            
            print(f"📊 Channels: {n_channels}, Sample width: {sample_width}, Rate: {frame_rate}, Frames: {n_frames}")
            
            # Read audio data
            audio_data = wav_file.readframes(n_frames)
            
            # Convert byte data to numpy array
            audio_array = np.frombuffer(audio_data, dtype=np.int16)
            
            # Reshape if stereo
            if n_channels == 2:
                audio_array = audio_array.reshape(-1, 2)
                # Convert to mono by averaging channels
                audio_array = np.mean(audio_array, axis=1)
            
            # Convert to float32 and normalize
            audio_float = audio_array.astype(np.float32) / 32768.0
            
            # Resample to 16kHz if needed
            if frame_rate != 16000:
                print(f"🔄 Resampling from {frame_rate} to 16000...")
                num_samples = int(len(audio_float) * 16000 / frame_rate)
                audio_float = signal.resample(audio_float, num_samples)
                frame_rate = 16000
            
            print(f"✅ Loaded audio: {len(audio_float)} samples at {frame_rate}Hz")
            return audio_float, frame_rate
            
    except Exception as e:
        print(f"❌ Audio loading failed: {e}")
        raise
