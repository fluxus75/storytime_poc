import subprocess
from pathlib import Path
from typing import List
import tempfile
import uuid

from app.services.fileio import ensure_dir

class AudioService:
    def __init__(self):
        self.ffmpeg_cmd = "ffmpeg"
    
    async def create_concat_playlist(self, audio_files: List[str], output_path: Path) -> None:
        """Create ffmpeg concat playlist file."""
        ensure_dir(output_path.parent)
        
        with open(output_path, "w", encoding="utf-8") as f:
            for audio_file in audio_files:
                # Convert to absolute path and escape for ffmpeg
                abs_path = Path(audio_file).resolve()
                f.write(f"file '{abs_path}'\n")
    
    async def concatenate_audio(self, playlist_path: Path, output_path: Path) -> Path:
        """Concatenate audio files using ffmpeg."""
        ensure_dir(output_path.parent)
        
        cmd = [
            self.ffmpeg_cmd, "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(playlist_path),
            "-c", "copy",
            str(output_path)
        ]
        
        try:
            result = subprocess.run(
                cmd,
                check=True,
                capture_output=True,
                text=True
            )
            return output_path
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Audio concatenation failed: {e.stderr}")
    
    async def convert_audio_format(
        self, 
        input_path: Path, 
        output_path: Path, 
        format: str = "mp3"
    ) -> Path:
        """Convert audio file to specified format."""
        ensure_dir(output_path.parent)
        
        cmd = [
            self.ffmpeg_cmd, "-y",
            "-i", str(input_path),
            str(output_path)
        ]
        
        try:
            result = subprocess.run(
                cmd,
                check=True,
                capture_output=True,
                text=True
            )
            return output_path
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Audio conversion failed: {e.stderr}")
    
    async def get_audio_duration(self, audio_path: Path) -> float:
        """Get audio duration in seconds."""
        cmd = [
            "ffprobe", "-v", "quiet",
            "-show_entries", "format=duration",
            "-of", "csv=p=0",
            str(audio_path)
        ]
        
        try:
            result = subprocess.run(
                cmd,
                check=True,
                capture_output=True,
                text=True
            )
            return float(result.stdout.strip())
        except (subprocess.CalledProcessError, ValueError) as e:
            raise RuntimeError(f"Failed to get audio duration: {str(e)}")

# Global audio service instance
audio_service = AudioService()