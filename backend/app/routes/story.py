from fastapi import APIRouter, HTTPException
from pathlib import Path

from app.models import Story
from app.config import settings
from app.services.fileio import read_json

router = APIRouter()

@router.get(
    "/story/{story_id}",
    response_model=Story,
    summary="Get story by ID",
    description="Retrieve a complete story with all scenes by story identifier"
)
async def get_story(story_id: str) -> Story:
    """
    Get story data including all scenes.
    
    - **story_id**: Unique story identifier (e.g., 'tiger_persimmon_kr_v1')
    """
    story_path = settings.stories_path / f"{story_id}.json"
    
    # Debug logging
    print(f"DEBUG: Looking for story at: {story_path.absolute()}")
    print(f"DEBUG: File exists: {story_path.exists()}")
    print(f"DEBUG: DATA_DIR: {settings.DATA_DIR}")
    
    if not story_path.exists():
        raise HTTPException(
            status_code=404, 
            detail={
                "error": f"Story '{story_id}' not found",
                "searched_path": str(story_path.absolute()),
                "data_dir": settings.DATA_DIR,
                "stories_dir_exists": settings.stories_path.exists()
            }
        )
    
    try:
        story_data = read_json(story_path)
        return Story(**story_data)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to load story: {str(e)}"
        )