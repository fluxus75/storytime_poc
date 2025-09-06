import pytest
import tempfile
from pathlib import Path
import shutil

from app.config import settings

@pytest.fixture(scope="function")
def temp_data_dir():
    """Create temporary data directory for tests."""
    with tempfile.TemporaryDirectory() as temp_dir:
        # Store original DATA_DIR
        original_data_dir = settings.DATA_DIR
        
        # Override settings for test
        settings.DATA_DIR = temp_dir
        
        # Create basic directory structure
        data_path = Path(temp_dir)
        (data_path / "stories").mkdir(parents=True, exist_ok=True)
        (data_path / "audio" / "ai" / "narration").mkdir(parents=True, exist_ok=True)
        (data_path / "audio" / "ai" / "mother").mkdir(parents=True, exist_ok=True)
        (data_path / "audio" / "user").mkdir(parents=True, exist_ok=True)
        (data_path / "audio" / "tts").mkdir(parents=True, exist_ok=True)
        (data_path / "audio" / "renders").mkdir(parents=True, exist_ok=True)
        (data_path / "sessions").mkdir(parents=True, exist_ok=True)
        
        yield temp_dir
        
        # Restore original settings
        settings.DATA_DIR = original_data_dir