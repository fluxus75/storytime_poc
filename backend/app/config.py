from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from dotenv import load_dotenv

# Resolve project root and .env path relative to this file
PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = PROJECT_ROOT / ".env"

# Load .env explicitly for any non-pydantic consumers
load_dotenv(dotenv_path=ENV_PATH)


class Settings(BaseSettings):
    # Load environment from the project root .env
    model_config = SettingsConfigDict(
        env_file=str(ENV_PATH),
        env_file_encoding="utf-8",
    )

    # Defaults are safe for this repo layout; env can override
    DATA_DIR: str = str(Path(__file__).resolve().parents[1] / "data")
    TTS_API_URL: str = "https://api.elevenlabs.io/v1"
    ELEVENLABS_API_KEY: str = ""
    ELEVENLABS_VOICE_ID: str = "xYWUvKNK6zWCgsdAK7Wi"
    WHISPER_CLI: str = "whisper"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False

    @property
    def data_path(self) -> Path:
        return Path(self.DATA_DIR)

    @property
    def stories_path(self) -> Path:
        return self.data_path / "stories"

    @property
    def audio_path(self) -> Path:
        return self.data_path / "audio"

    @property
    def sessions_path(self) -> Path:
        return self.data_path / "sessions"


settings = Settings()
