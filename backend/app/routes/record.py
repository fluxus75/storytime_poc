from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pathlib import Path

from app.models import RecordUploadRes, STTReq, STTRes, UserRecord
from app.config import settings
from app.services.fileio import ensure_dir, append_jsonl
from app.services.stt_service import stt_service

router = APIRouter()

@router.post(
    "/record/upload",
    response_model=RecordUploadRes,
    summary="Upload user audio recording",
    description="Upload audio file for a specific scene in a session"
)
async def upload_recording(
    session_id: str = Form(..., description="Session identifier"),
    scene_id: int = Form(..., description="Scene number"),
    audio: UploadFile = File(..., description="Audio file (webm format)")
) -> RecordUploadRes:
    """
    Upload user's audio recording for a scene.
    
    - **session_id**: Session identifier from /session/start
    - **scene_id**: Scene number to record for
    - **audio**: Audio file in webm format
    """
    try:
        # Validate file type
        if not audio.filename or not audio.filename.endswith(('.webm', '.wav', '.mp3')):
            raise HTTPException(
                status_code=400,
                detail="Audio file must be in webm, wav, or mp3 format"
            )
        
        # Create user audio directory
        user_dir = settings.audio_path / "user" / session_id
        ensure_dir(user_dir)
        
        # Save uploaded file
        file_path = user_dir / f"scene{scene_id}.webm"
        with open(file_path, "wb") as f:
            content = await audio.read()
            f.write(content)
        
        # Return relative URL path
        audio_url = f"/audio/user/{session_id}/scene{scene_id}.webm"
        return RecordUploadRes(raw_audio_url=audio_url)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to upload recording: {str(e)}"
        )

@router.post(
    "/stt/run",
    response_model=STTRes,
    summary="Convert speech to text",
    description="Process uploaded audio file through STT (Speech-to-Text) pipeline"
)
async def run_stt(req: STTReq) -> STTRes:
    """
    Convert speech to text using Whisper.
    
    - **session_id**: Session identifier
    - **scene_id**: Scene number
    - **raw_audio_url**: Path to audio file for processing
    """
    try:
        # Get audio file path
        audio_path = settings.data_path / req.raw_audio_url.lstrip("/")
        
        if not audio_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Audio file not found: {req.raw_audio_url}"
            )
        
        # Process STT
        stt_text, confidence = await stt_service.process_audio_file(audio_path)
        
        # Save record to session
        record = UserRecord(
            scene_id=req.scene_id,
            raw_audio_url=req.raw_audio_url,
            stt_text=stt_text,
            stt_confidence=confidence,
            status="done"
        )
        
        records_path = settings.sessions_path / req.session_id / "records.jsonl"
        append_jsonl(records_path, record.model_dump())
        
        return STTRes(stt_text=stt_text, confidence=confidence)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"STT processing failed: {str(e)}"
        )