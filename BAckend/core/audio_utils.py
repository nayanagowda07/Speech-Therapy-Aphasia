"""
Audio utilities for handling WebM and other formats
"""

import numpy as np
from scipy.io import wavfile
import subprocess
import tempfile
import os

def decode_webm_with_ffmpeg(webm_bytes: bytes, output_wav_path: str) -> str:
    """
    Decode WebM to WAV using ffmpeg
    
    Args:
        webm_bytes: Raw WebM audio bytes
        output_wav_path: Path to save WAV file
    
    Returns:
        Path to decoded WAV file
    """
    try:
        print(f"🔄 Decoding WebM using ffmpeg...")
        
        # Save WebM to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as tmp_webm:
            tmp_webm_path = tmp_webm.name
            tmp_webm.write(webm_bytes)
        
        # Use ffmpeg to convert WebM to WAV
        wav_path = output_wav_path if output_wav_path.endswith('.wav') else output_wav_path + '.wav'
        
        # Find ffmpeg executable
        ffmpeg_paths = [
            'ffmpeg',
            r'C:\Program Files\ffmpeg\bin\ffmpeg.exe',
            r'C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe',
        ]
        
        ffmpeg_exe = None
        for path in ffmpeg_paths:
            try:
                result = subprocess.run([path, '-version'], capture_output=True, timeout=2)
                if result.returncode == 0:
                    ffmpeg_exe = path
                    break
            except:
                continue
        
        if not ffmpeg_exe:
            raise Exception("FFmpeg not found")
        
        print(f"✅ Using ffmpeg: {ffmpeg_exe}")
        
        # Convert WebM to WAV
        cmd = [
            ffmpeg_exe,
            '-i', tmp_webm_path,
            '-acodec', 'pcm_s16le',
            '-ar', '16000',
            '-ac', '1',
            '-y',
            wav_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, timeout=30)
        
        # Clean up temp WebM file
        try:
            os.unlink(tmp_webm_path)
        except:
            pass
        
        if result.returncode != 0:
            raise Exception(f"FFmpeg failed: {result.stderr.decode()}")
        
        print(f"✅ Decoded WebM to WAV: {wav_path}")
        return wav_path
        
    except Exception as e:
        print(f"❌ WebM decoding failed: {e}")
        raise

def save_webm_as_wav(webm_bytes: bytes, output_path: str) -> str:
    """
    Save WebM bytes as WAV file
    Tries ffmpeg first, falls back to treating as raw PCM
    
    Args:
        webm_bytes: Raw WebM audio bytes
        output_path: Path to save WAV file
    
    Returns:
        Path to WAV file
    """
    try:
        # Try ffmpeg first
        try:
            return decode_webm_with_ffmpeg(webm_bytes, output_path)
        except Exception as e:
            print(f"⚠️ FFmpeg decoding failed: {e}")
            print(f"🔄 Falling back to raw PCM interpretation...")
        
        # Fallback: treat as raw PCM audio
        wav_path = output_path if output_path.endswith('.wav') else output_path + '.wav'
        
        # Convert bytes to int16 samples
        audio_samples = np.frombuffer(webm_bytes, dtype=np.int16)
        
        # Save as WAV
        wavfile.write(wav_path, 16000, audio_samples)
        
        print(f"✅ Saved as WAV (raw PCM): {wav_path}")
        return wav_path
        
    except Exception as e:
        print(f"❌ WAV saving failed: {e}")
        raise
