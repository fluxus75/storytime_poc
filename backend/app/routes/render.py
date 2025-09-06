from fastapi import APIRouter, HTTPException
from pathlib import Path
import json
import uuid
from typing import List, Dict, Any

from app.models import RenderPlaylistReq, RenderPlaylistRes, RenderConcatReq, RenderConcatRes, Story
from app.config import settings
from app.services.fileio import read_json, atomic_write_json, ensure_dir
from app.services.audio import audio_service

router = APIRouter()

async def load_session_records(session_id: str) -> List[Dict[str, Any]]:
    """Load all records from session JSONL file."""
    records_path = settings.sessions_path / session_id / "records.jsonl"
    records = []
    
    if records_path.exists():
        with open(records_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    records.append(json.loads(line.strip()))
    
    return records

@router.post(
    "/render/playlist",
    response_model=RenderPlaylistRes,
    summary="Generate audio playlist",
    description="Create playlist combining AI audio and user TTS audio for all scenes"
)
async def create_playlist(req: RenderPlaylistReq) -> RenderPlaylistRes:
    """
    Generate playlist for final audio rendering.
    
    Combines AI pre-recorded audio and user TTS audio in scene order.
    
    - **session_id**: Session identifier
    """
    try:
        # Load story data (assume tiger_persimmon_kr_v1 for POC)
        story_path = settings.stories_path / "tiger_persimmon_kr_v1.json"
        if not story_path.exists():
            raise HTTPException(404, "Story data not found")
        
        story_data = read_json(story_path)
        story = Story(**story_data)
        
        # Load session records
        records = await load_session_records(req.session_id)
        user_scenes = {r["scene_id"]: r for r in records}
        
        # Build playlist
        playlist = []
        for scene in story.scenes:
            if scene.speaker_type == "AI":
                # Use pre-recorded AI audio
                if scene.ai_audio_url:
                    audio_path = settings.data_path / scene.ai_audio_url.lstrip("/")
                    if audio_path.exists():
                        playlist.append(str(audio_path.absolute()))
            else:
                # Use TTS audio from user recording
                tts_path = settings.audio_path / "tts" / req.session_id / f"scene{scene.scene_id}.mp3"
                if tts_path.exists():
                    playlist.append(str(tts_path.absolute()))
        
        # Save playlist
        playlist_data = {
            "session_id": req.session_id,
            "playlist": playlist,
            "total_scenes": len(playlist)
        }
        
        playlist_path = settings.sessions_path / req.session_id / "playlist.json"
        atomic_write_json(playlist_path, playlist_data)
        
        return RenderPlaylistRes(playlist_url=f"/sessions/{req.session_id}/playlist.json")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create playlist: {str(e)}"
        )

@router.post(
    "/render/concat",
    response_model=RenderConcatRes,
    summary="Concatenate final audio",
    description="Create final concatenated audio file from playlist"
)
async def concatenate_audio(req: RenderConcatReq) -> RenderConcatRes:
    """
    Create final concatenated audio file.
    
    Combines all audio files from the session playlist into a single MP3.
    
    - **session_id**: Session identifier
    """
    try:
        # Load playlist
        playlist_path = settings.sessions_path / req.session_id / "playlist.json"
        if not playlist_path.exists():
            raise HTTPException(404, "Playlist not found. Run /render/playlist first.")
        
        playlist_data = read_json(playlist_path)
        audio_files = playlist_data["playlist"]
        
        if not audio_files:
            raise HTTPException(400, "No audio files in playlist")
        
        # Create concat playlist file for ffmpeg
        renders_dir = settings.audio_path / "renders"
        ensure_dir(renders_dir)
        
        render_id = f"render_{uuid.uuid4().hex[:8]}"
        concat_list_path = renders_dir / f"{render_id}_playlist.txt"
        output_path = renders_dir / f"{render_id}.mp3"
        
        # Create ffmpeg concat file
        await audio_service.create_concat_playlist(audio_files, concat_list_path)
        
        # Concatenate audio
        await audio_service.concatenate_audio(concat_list_path, output_path)
        
        # Clean up concat list
        concat_list_path.unlink(missing_ok=True)
        
        return RenderConcatRes(concat_url=f"/audio/renders/{render_id}.mp3")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Audio concatenation failed: {str(e)}"
        )