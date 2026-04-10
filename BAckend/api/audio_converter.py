"""
Audio conversion utilities using ffmpeg
Converts WebM, MP3, and other formats to WAV for ASR processing
"""

import subprocess
import os
import tempfile
from pathlib import Path
import shutil

def find_ffmpeg():
    """Find ffmpeg executable in system PATH or common locations"""
    # Try common Windows paths
    common_paths = [
        r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
        r"C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe",
        r"C:\ffmpeg\bin\ffmpeg.exe",
        r"C:\Users\HP\AppData\Local\Programs\ffmpeg\bin\ffmpeg.exe",
    ]
    
    # First try shutil.which (checks PATH)
    ffmpeg_path = shutil.which('ffmpeg')
    if ffmpeg_path:
        print(f"✅ Found ffmpeg in PATH: {ffmpeg_path}")
        return ffmpeg_path
    
    # Try common locations
    for path in common_paths:
        if os.path.exists(path):
            print(f"✅ Found ffmpeg at: {path}")
            return path
    
    print(f"❌ FFmpeg not found in PATH or common locations")
    return None

def convert_to_wav(input_audio_path: str) -> str:
    """
    Convert audio file to WAV format using ffmpeg
    
    Args:
        input_audio_path: Path to input audio file (any format)
    
    Returns:
        Path to converted WAV file
    """
    try:
        # Check if already WAV format
        if input_audio_path.lower().endswith('.wav'):
            print(f"✅ Audio already in WAV format: {input_audio_path}")
            return input_audio_path
        
        # Create output WAV file path
        output_wav_path = input_audio_path.replace(os.path.splitext(input_audio_path)[1], '.wav')
        
        print(f"🔄 Converting audio to WAV format...")
        print(f"📥 Input: {input_audio_path}")
        print(f"📤 Output: {output_wav_path}")
        
        # Find ffmpeg
        ffmpeg_path = find_ffmpeg()
        if not ffmpeg_path:
            raise Exception("FFmpeg not found in system")
        
        # Run ffmpeg conversion
        cmd = [
            ffmpeg_path,
            '-i', input_audio_path,
            '-acodec', 'pcm_s16le',
            '-ar', '16000',
            '-ac', '1',
            '-y',
            output_wav_path
        ]
        
        print(f"🔧 Running: {' '.join(cmd)}")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode != 0:
            print(f"❌ FFmpeg error: {result.stderr}")
            raise Exception(f"FFmpeg conversion failed: {result.stderr}")
        
        # Verify output file exists and has content
        if not os.path.exists(output_wav_path):
            raise Exception(f"Output file not created: {output_wav_path}")
        
        output_size = os.path.getsize(output_wav_path)
        if output_size < 100:
            raise Exception(f"Output file too small ({output_size} bytes)")
        
        print(f"✅ Audio converted successfully to: {output_wav_path} ({output_size} bytes)")
        
        # Delete original file if it's different from output
        if input_audio_path != output_wav_path and os.path.exists(input_audio_path):
            try:
                os.unlink(input_audio_path)
                print(f"🗑️ Deleted temporary input file: {input_audio_path}")
            except:
                pass
        
        return output_wav_path
        
    except subprocess.TimeoutExpired:
        print(f"❌ FFmpeg conversion timeout")
        raise Exception("Audio conversion timeout")
    except Exception as e:
        print(f"❌ Audio conversion error: {str(e)}")
        raise

def validate_audio_format(file_path: str) -> bool:
    """
    Validate if audio file is in proper WAV format
    
    Args:
        file_path: Path to audio file
    
    Returns:
        True if valid WAV, False otherwise
    """
    try:
        with open(file_path, 'rb') as f:
            header = f.read(4)
            # Check for RIFF header (WAV format)
            if header == b'RIFF':
                print(f"✅ Valid WAV file: {file_path}")
                return True
            else:
                print(f"⚠️ Not a standard WAV file, attempting conversion...")
                return False
    except Exception as e:
        print(f"❌ Error validating audio: {e}")
        return False
