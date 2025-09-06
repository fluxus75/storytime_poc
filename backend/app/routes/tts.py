from fastapi import APIRouter, HTTPException

from app.models import TTSReq, TTSRes
from app.config import settings
from app.services.tts_service import tts_service

router = APIRouter()

@router.post(
    "/tts/run",
    response_model=TTSRes,
    summary="Generate character voice",
    description="Convert text to speech using character voice transformation"
)
async def run_tts(req: TTSReq) -> TTSRes:
    """
    Generate TTS audio with character voice.
    
    - **session_id**: Session identifier
    - **scene_id**: Scene number
    - **text**: Text to convert to speech
    - **voice_id**: Character voice identifier (tiger01, mother01, narr01)
    """
    try:
        # Generate TTS audio (service handles availability/fallback)
        output_path = await tts_service.generate_voice(
            text=req.text,
            voice_id=req.voice_id,
            session_id=req.session_id,
            scene_id=req.scene_id
        )
        
        # Return relative URL path
        tts_url = f"/audio/tts/{req.session_id}/scene{req.scene_id}.mp3"
        return TTSRes(tts_url=tts_url)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"TTS generation failed: {str(e)}"
        )

@router.get(
    "/tts/health",
    summary="Check TTS service health",
    description="Check if external TTS service is available"
)
async def tts_health():
    """Check TTS service availability."""
    is_available = await tts_service.is_service_available()
    return {
        "tts_service_available": is_available,
        "tts_api_url": settings.TTS_API_URL,
        "elevenlabs_voice_id": settings.ELEVENLABS_VOICE_ID,
        "debug_mode": settings.DEBUG,
        "api_key_present": bool(settings.ELEVENLABS_API_KEY),
    }
