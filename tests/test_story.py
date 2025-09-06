import pytest
from fastapi.testclient import TestClient
from pathlib import Path
import json
import tempfile
import os

from app.main import app
from app.config import settings

client = TestClient(app)

@pytest.fixture
def temp_data_dir():
    """Create temporary data directory for testing."""
    with tempfile.TemporaryDirectory() as temp_dir:
        # Override settings for test
        original_data_dir = settings.DATA_DIR
        settings.DATA_DIR = temp_dir
        
        # Create test story file
        stories_dir = Path(temp_dir) / "stories"
        stories_dir.mkdir(parents=True, exist_ok=True)
        
        test_story = {
            "story_id": "test_story",
            "title": "Test Story",
            "language": "ko-KR",
            "scenes": [
                {
                    "scene_id": 1,
                    "role": "narration",
                    "speaker_type": "AI",
                    "character_voice_id": "narr01",
                    "text": "테스트 나래이션입니다.",
                    "ai_audio_url": "/audio/ai/narration/scene1.mp3"
                }
            ]
        }
        
        with open(stories_dir / "test_story.json", "w", encoding="utf-8") as f:
            json.dump(test_story, f, ensure_ascii=False, indent=2)
        
        yield temp_dir
        
        # Restore original settings
        settings.DATA_DIR = original_data_dir

def test_get_story_success(temp_data_dir):
    """Test successful story retrieval."""
    response = client.get("/api/story/test_story")
    assert response.status_code == 200
    
    data = response.json()
    assert data["story_id"] == "test_story"
    assert data["title"] == "Test Story"
    assert len(data["scenes"]) == 1
    assert data["scenes"][0]["text"] == "테스트 나래이션입니다."

def test_get_story_not_found(temp_data_dir):
    """Test story not found error."""
    response = client.get("/api/story/nonexistent_story")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()

def test_root_endpoint():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert "StoryTime POC API" in response.json()["message"]

def test_health_endpoint():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"