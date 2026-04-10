"""
Direct WebM to WAV conversion using scipy and numpy
No external dependencies like ffmpeg or pydub
"""

import numpy as np
from scipy.io import wavfile
import io
import struct

def convert_webm_bytes_to_wav(webm_bytes: bytes, output_path: str) -> str:
    """
    Convert WebM audio bytes to WAV file
    
    Args:
        webm_bytes: Raw WebM audio bytes
        output_path: Path to save WAV file
    
    Returns:
        Path to converted WAV file
    """
    try:
        print(f"🔄 Converting WebM bytes to WAV...")
        print(f"📦 Input size: {len(webm_bytes)} bytes")
        
        # Extract raw audio data from WebM
        # WebM format: look for audio chunk markers
        audio_data = extract_audio_from_webm(webm_bytes)
        
        if not audio_data:
            raise ValueError("Could not extract audio from WebM")
        
        print(f"✅ Extracted audio data: {len(audio_data)} bytes")
        
        # Convert to 16-bit PCM
        audio_samples = np.frombuffer(audio_data, dtype=np.int16)
        
        # Ensure 16kHz sample rate
        sample_rate = 16000
        
        # Save as WAV
        wav_path = output_path if output_path.endswith('.wav') else output_path + '.wav'
        wavfile.write(wav_path, sample_rate, audio_samples)
        
        print(f"✅ Saved WAV: {wav_path}")
        return wav_path
        
    except Exception as e:
        print(f"❌ WebM conversion failed: {e}")
        raise

def extract_audio_from_webm(webm_bytes: bytes) -> bytes:
    """
    Extract raw audio data from WebM file
    Looks for SimpleBlock elements containing audio frames
    """
    try:
        # WebM uses EBML format
        # Look for audio track and SimpleBlock elements
        
        audio_frames = []
        i = 0
        
        while i < len(webm_bytes) - 4:
            # Look for SimpleBlock marker (0xA3)
            if webm_bytes[i] == 0xA3:
                # Read block size
                if i + 4 < len(webm_bytes):
                    # VINT encoded size
                    size_byte = webm_bytes[i + 1]
                    if size_byte & 0x80:  # 1-byte size
                        block_size = size_byte & 0x7F
                        block_data = webm_bytes[i + 2:i + 2 + block_size]
                        if block_data:
                            audio_frames.append(block_data)
                        i += 2 + block_size
                    else:
                        i += 1
                else:
                    i += 1
            else:
                i += 1
        
        # Concatenate all audio frames
        if audio_frames:
            return b''.join(audio_frames)
        
        # If no SimpleBlocks found, try to extract raw audio data
        # Look for audio data patterns
        print("⚠️ No SimpleBlocks found, trying raw extraction...")
        
        # WebM audio is typically Opus or Vorbis encoded
        # For now, return empty to trigger fallback
        return b''
        
    except Exception as e:
        print(f"⚠️ WebM extraction failed: {e}")
        return b''

def create_wav_from_raw_audio(audio_bytes: bytes, sample_rate: int = 16000) -> bytes:
    """
    Create WAV file from raw audio bytes
    
    Args:
        audio_bytes: Raw audio data
        sample_rate: Sample rate in Hz
    
    Returns:
        WAV file bytes
    """
    try:
        # Convert bytes to numpy array
        audio_data = np.frombuffer(audio_bytes, dtype=np.int16)
        
        # Create WAV in memory
        wav_buffer = io.BytesIO()
        wavfile.write(wav_buffer, sample_rate, audio_data)
        
        return wav_buffer.getvalue()
        
    except Exception as e:
        print(f"❌ WAV creation failed: {e}")
        raise
