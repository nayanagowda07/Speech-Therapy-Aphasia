"""
Direct WebM to WAV conversion without ffmpeg
Uses pydub with built-in decoders
"""

import io
import numpy as np
from pydub import AudioSegment
import wave

def webm_to_wav(webm_path: str) -> str:
    """
    Convert WebM audio file to WAV format
    
    Args:
        webm_path: Path to WebM file
    
    Returns:
        Path to converted WAV file
    """
    try:
        print(f"🔄 Converting WebM to WAV: {webm_path}")
        
        # Load WebM with pydub
        audio = AudioSegment.from_file(webm_path, format="webm")
        
        print(f"✅ Loaded WebM audio")
        print(f"📊 Sample rate: {audio.frame_rate}")
        print(f"📊 Channels: {audio.channels}")
        print(f"📊 Duration: {len(audio) / 1000:.2f}s")
        
        # Resample to 16kHz if needed
        if audio.frame_rate != 16000:
            print(f"🔄 Resampling from {audio.frame_rate} to 16000...")
            audio = audio.set_frame_rate(16000)
        
        # Convert to mono if stereo
        if audio.channels != 1:
            print(f"🔄 Converting from {audio.channels} channels to mono...")
            audio = audio.set_channels(1)
        
        # Export to WAV
        wav_path = webm_path.replace('.webm', '.wav')
        audio.export(wav_path, format="wav")
        
        print(f"✅ Converted to WAV: {wav_path}")
        
        # Verify WAV file
        with open(wav_path, 'rb') as f:
            header = f.read(4)
            if header == b'RIFF':
                print(f"✅ Valid WAV file created")
            else:
                print(f"⚠️ WAV header check failed: {header}")
        
        return wav_path
        
    except Exception as e:
        print(f"❌ WebM to WAV conversion failed: {e}")
        raise

def convert_audio_blob_to_wav(audio_bytes: bytes, output_path: str) -> str:
    """
    Convert audio bytes (WebM) to WAV file
    
    Args:
        audio_bytes: Raw audio bytes
        output_path: Path to save WAV file
    
    Returns:
        Path to converted WAV file
    """
    try:
        print(f"🔄 Converting audio blob to WAV...")
        print(f"📦 Input size: {len(audio_bytes)} bytes")
        
        # Create BytesIO object from bytes
        audio_io = io.BytesIO(audio_bytes)
        
        # Try to load as WebM
        try:
            audio = AudioSegment.from_file(audio_io, format="webm")
            print(f"✅ Loaded as WebM")
        except Exception as e:
            print(f"⚠️ WebM load failed: {e}, trying auto-detect...")
            audio_io.seek(0)
            audio = AudioSegment.from_file(audio_io)
            print(f"✅ Loaded with auto-detect")
        
        print(f"📊 Sample rate: {audio.frame_rate}")
        print(f"📊 Channels: {audio.channels}")
        print(f"📊 Duration: {len(audio) / 1000:.2f}s")
        
        # Resample to 16kHz if needed
        if audio.frame_rate != 16000:
            print(f"🔄 Resampling from {audio.frame_rate} to 16000...")
            audio = audio.set_frame_rate(16000)
        
        # Convert to mono if stereo
        if audio.channels != 1:
            print(f"🔄 Converting from {audio.channels} channels to mono...")
            audio = audio.set_channels(1)
        
        # Export to WAV
        wav_path = output_path if output_path.endswith('.wav') else output_path + '.wav'
        audio.export(wav_path, format="wav")
        
        print(f"✅ Converted to WAV: {wav_path}")
        
        # Verify WAV file
        with open(wav_path, 'rb') as f:
            header = f.read(4)
            if header == b'RIFF':
                print(f"✅ Valid WAV file created")
            else:
                print(f"⚠️ WAV header check failed: {header}")
        
        return wav_path
        
    except Exception as e:
        print(f"❌ Audio blob to WAV conversion failed: {e}")
        raise
