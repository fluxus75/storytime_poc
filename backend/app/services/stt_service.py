import subprocess
import tempfile
from pathlib import Path
from typing import Tuple
import os

from app.config import settings

class STTService:
    def __init__(self):
        self.whisper_cmd = settings.WHISPER_CLI
    
    async def convert_webm_to_wav(self, webm_path: Path) -> Path:
        """Convert webm file to wav format for Whisper processing."""
        wav_path = webm_path.with_suffix(".wav")
        
        cmd = [
            "ffmpeg", "-y", 
            "-i", str(webm_path),
            "-ar", "16000",  # 16kHz sample rate
            "-ac", "1",      # mono
            str(wav_path)
        ]
        
        try:
            result = subprocess.run(
                cmd, 
                check=True, 
                capture_output=True, 
                text=True
            )
            return wav_path
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"FFmpeg conversion failed: {e.stderr}")
    
    async def transcribe_audio(self, audio_path: Path) -> Tuple[str, float]:
        """Transcribe audio file using Whisper."""
        try:
            # Whisper CLI command
            cmd = [
                self.whisper_cmd,
                str(audio_path),
                "--language", "ko",
                "--model", "small",
                "--output_format", "txt",
                "--output_dir", str(audio_path.parent)
            ]
            
            result = subprocess.run(
                cmd,
                check=True,
                capture_output=True,
                text=True
            )
            
            # Read the generated txt file
            txt_path = audio_path.with_suffix(".txt")
            if not txt_path.exists():
                raise RuntimeError(f"Whisper output file not found: {txt_path}")
            
            text = txt_path.read_text(encoding="utf-8").strip()
            
            # For now, return a fixed confidence score
            # In production, you might parse Whisper's verbose output for actual confidence
            confidence = 0.9
            
            return text, confidence
            
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Whisper transcription failed: {e.stderr}")
        except Exception as e:
            raise RuntimeError(f"STT processing error: {str(e)}")
    
    async def process_audio_file(self, webm_path: Path) -> Tuple[str, float]:
        """Complete STT pipeline: webm -> wav -> transcription."""
        # Convert webm to wav
        wav_path = await self.convert_webm_to_wav(webm_path)
        
        # Transcribe
        text, confidence = await self.transcribe_audio(wav_path)
        
        return text, confidence

# Global STT service instance
stt_service = STTService()