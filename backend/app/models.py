from pydantic import BaseModel, Field
from typing import List, Optional

class Scene(BaseModel):
    scene_id: int = Field(..., description="Scene sequence number")
    role: str = Field(..., description="Character role: narration, mother, or tiger")
    speaker_type: str = Field(..., description="AI or USER")
    character_voice_id: str = Field(..., description="Voice character identifier")
    text: str = Field(..., description="Dialogue text to be spoken")
    ai_audio_url: Optional[str] = Field(None, description="Pre-recorded audio URL for AI scenes")

class Story(BaseModel):
    story_id: str = Field(..., description="Unique story identifier")
    title: str = Field(..., description="Story title")
    language: str = Field(..., description="Language code (e.g., ko-KR)")
    scenes: List[Scene] = Field(..., description="List of story scenes")

class SessionStartRes(BaseModel):
    session_id: str = Field(..., description="Generated session identifier")

class RecordUploadReq(BaseModel):
    session_id: str = Field(..., description="Session identifier")
    scene_id: int = Field(..., description="Scene number")

class RecordUploadRes(BaseModel):
    raw_audio_url: str = Field(..., description="Path to uploaded audio file")

class STTReq(BaseModel):
    session_id: str = Field(..., description="Session identifier")
    scene_id: int = Field(..., description="Scene number")
    raw_audio_url: str = Field(..., description="Path to audio file for STT processing")

class STTRes(BaseModel):
    stt_text: str = Field(..., description="Recognized text from speech")
    confidence: float = Field(..., description="Confidence score (0.0-1.0)")

class TTSReq(BaseModel):
    session_id: str = Field(..., description="Session identifier")
    scene_id: int = Field(..., description="Scene number")
    text: str = Field(..., description="Text to convert to speech")
    voice_id: str = Field(..., description="Character voice identifier")

class TTSRes(BaseModel):
    tts_url: str = Field(..., description="Path to generated TTS audio file")

class RenderPlaylistReq(BaseModel):
    session_id: str = Field(..., description="Session identifier")

class RenderPlaylistRes(BaseModel):
    playlist_url: str = Field(..., description="Path to generated playlist file")

class RenderConcatReq(BaseModel):
    session_id: str = Field(..., description="Session identifier")

class RenderConcatRes(BaseModel):
    concat_url: str = Field(..., description="Path to final concatenated audio file")

class UserRecord(BaseModel):
    scene_id: int
    raw_audio_url: str
    stt_text: str
    stt_confidence: float
    status: str = "done"