from fastapi import APIRouter, HTTPException
from pathlib import Path

from app.models import SessionStartRes
from app.config import settings
from app.services.fileio import generate_session_id, ensure_dir

router = APIRouter()

@router.post(
    "/session/start",
    response_model=SessionStartRes,
    summary="Start new reading session",
    description="Create a new reading session with unique session ID"
)
async def start_session() -> SessionStartRes:
    """
    Start a new reading session.
    
    Creates a unique session ID and initializes session directory structure.
    Returns the session ID for subsequent API calls.
    """
    try:
        session_id = generate_session_id()
        
        # Create session directory
        session_dir = settings.sessions_path / session_id
        ensure_dir(session_dir)
        
        # Create audio directories for this session
        user_audio_dir = settings.audio_path / "user" / session_id
        tts_audio_dir = settings.audio_path / "tts" / session_id
        ensure_dir(user_audio_dir)
        ensure_dir(tts_audio_dir)
        
        return SessionStartRes(session_id=session_id)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create session: {str(e)}"
        )