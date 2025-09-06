import pytest
from fastapi.testclient import TestClient
import tempfile
from pathlib import Path

from app.main import app
from app.config import settings

client = TestClient(app)

@pytest.fixture
def temp_data_dir():
    """Create temporary data directory for testing."""
    with tempfile.TemporaryDirectory() as temp_dir:
        original_data_dir = settings.DATA_DIR
        settings.DATA_DIR = temp_dir
        yield temp_dir
        settings.DATA_DIR = original_data_dir

def test_start_session_success(temp_data_dir):
    """Test successful session creation."""
    response = client.post("/api/session/start")
    assert response.status_code == 200
    
    data = response.json()
    assert "session_id" in data
    session_id = data["session_id"]
    assert session_id.startswith("sess_")
    
    # Check that session directory was created
    session_dir = Path(temp_data_dir) / "sessions" / session_id
    assert session_dir.exists()
    
    # Check that audio directories were created
    user_audio_dir = Path(temp_data_dir) / "audio" / "user" / session_id
    tts_audio_dir = Path(temp_data_dir) / "audio" / "tts" / session_id
    assert user_audio_dir.exists()
    assert tts_audio_dir.exists()

def test_multiple_sessions_unique_ids(temp_data_dir):
    """Test that multiple sessions get unique IDs."""
    response1 = client.post("/api/session/start")
    response2 = client.post("/api/session/start")
    
    assert response1.status_code == 200
    assert response2.status_code == 200
    
    session_id1 = response1.json()["session_id"]
    session_id2 = response2.json()["session_id"]
    
    assert session_id1 != session_id2