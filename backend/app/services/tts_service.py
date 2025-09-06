import httpx
import subprocess
from pathlib import Path
from typing import Optional
import uuid

from app.config import settings
from app.services.fileio import ensure_dir

class TTSService:
    def __init__(self):
        # Prefer configured API URL
        self.base_url = settings.TTS_API_URL.rstrip("/")
        self.api_key = settings.ELEVENLABS_API_KEY
        self.voice_id = settings.ELEVENLABS_VOICE_ID
        # Keep conservative timeouts to avoid hanging
        self.timeout = httpx.Timeout(connect=5.0, read=25.0, write=5.0, pool=5.0)
    
    async def generate_voice(
        self, 
        text: str, 
        voice_id: str, 
        session_id: str, 
        scene_id: int
    ) -> Path:
        """Generate TTS audio using ElevenLabs API and save to file."""
        # Prepare output path
        tts_dir = settings.data_path / "audio" / "tts" / session_id
        ensure_dir(tts_dir)
        output_path = tts_dir / f"scene{scene_id}.mp3"

        # Fallback: if API key missing or DEBUG mode, generate mock audio
        if not self.api_key or settings.DEBUG:
            await self._generate_mock_voice(output_path)
            return output_path

        # Use provided voice_id if given, otherwise default from settings
        chosen_voice_id = voice_id or self.voice_id
        url = f"{self.base_url}/text-to-speech/{chosen_voice_id}"
        
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key
        }
        
        payload = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.5
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    url,
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                
                # Save audio data to file
                with open(output_path, "wb") as f:
                    f.write(response.content)
                
                return output_path
                
        except httpx.RequestError as e:
            raise RuntimeError(f"ElevenLabs API request failed: {str(e)}")
        except httpx.HTTPStatusError as e:
            raise RuntimeError(f"ElevenLabs API error {e.response.status_code}: {e.response.text}")
        except Exception as e:
            raise RuntimeError(f"TTS processing error: {str(e)}")
    
    async def is_service_available(self) -> bool:
        """Quickly probe the API without generating audio (non-billing)."""
        if not self.api_key:
            return False
        try:
            headers = {
                "Accept": "application/json",
                "xi-api-key": self.api_key,
            }
            # Use a lightweight endpoint; if it 401/403, treat as unavailable
            async with httpx.AsyncClient(timeout=httpx.Timeout(5.0)) as client:
                resp = await client.get(f"{self.base_url}/voices", headers=headers)
                return resp.status_code == 200
        except Exception:
            return False

    async def _generate_mock_voice(self, output_path: Path) -> None:
        """Generate a short silent MP3 as a mock TTS output using ffmpeg."""
        ensure_dir(output_path.parent)
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", "anullsrc=r=44100:cl=mono",
            "-t", "1",
            "-q:a", "9",
            str(output_path),
        ]
        try:
            subprocess.run(cmd, check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            # As a last resort, write an empty file to unblock flows
            with open(output_path, "wb") as f:
                f.write(b"")

# Global TTS service instance
tts_service = TTSService()
