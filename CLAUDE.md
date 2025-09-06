# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

StoryTime POC is a one-day hackathon prototype that enables children to read fairy tales with AI and then listen to their voice transformed into story characters. The current implementation focuses on the Korean fairy tale "호랑이와 곶감" (Tiger and Persimmon).

## Architecture

### Two-Phase Flow
1. **Interactive Reading**: AI plays pre-recorded scenes, user records their voice for character dialogue
2. **Playback**: Combined audio with user's voice transformed via TTS into character voices

### Tech Stack
- **Backend**: FastAPI with file-based storage (JSON/JSONL)
- **Frontend**: React with Web Audio API
- **Audio Processing**: ffmpeg for conversion and concatenation
- **STT**: Whisper for speech-to-text
- **TTS**: External TTS API for voice transformation

### Data Structure
Stories are composed of 4 scenes with 3 character types:
- `narration` (AI): Pre-recorded narrator voice
- `mother` (AI): Pre-recorded mother character voice  
- `tiger` (USER): User reads dialogue, gets voice-transformed in playback

## Directory Structure

```
backend/
  app/
    main.py          # FastAPI entry point
    config.py        # Environment settings
    models.py        # Pydantic schemas
    routes/          # API endpoints (story, session, record, tts, render)
    services/        # Business logic (fileio, stt_service, tts_service, audio)
  data/
    stories/         # Story JSON files (tiger_persimmon_kr_v1.json)
    audio/
      ai/            # Pre-recorded AI voices (narration/, mother/)
      user/          # User recordings per session
      tts/           # TTS-generated character voices
      renders/       # Final concatenated audio files
    sessions/        # Per-session data (records.jsonl, playlist.json)

frontend/
  src/
    components/      # React components (SceneView, AudioManager, MicIndicator)
    store/           # State management (useSceneStore)
```

## Common Commands

### Backend Development
```bash
# Install dependencies with UV
uv sync

# Run development server
uv run dev

# Run tests
uv run test

# Run specific test file
uv run pytest tests/test_story.py -v

# Test STT functionality (requires Whisper)
whisper audio_file.wav --language ko --model small --output_format txt
```

### Audio Processing
```bash
# Convert webm to wav for STT
ffmpeg -y -i input.webm -ar 16000 -ac 1 output.wav

# Concatenate audio files
ffmpeg -y -f concat -safe 0 -i playlist.txt -c copy output.mp3
```

## Key API Endpoints

- `GET /api/story/{story_id}` - Retrieve story scenes
- `POST /api/session/start` - Create new reading session
- `POST /api/record/upload` - Upload user audio recording
- `POST /api/stt/run` - Convert speech to text
- `POST /api/tts/run` - Generate character voice from text
- `POST /api/render/concat` - Create final concatenated audio

## Data Models

### Scene Structure
Each scene contains:
- `scene_id`: Sequence number
- `role`: Character type (narration/mother/tiger)
- `speaker_type`: AI or USER
- `text`: Dialogue text
- `ai_audio_url`: Pre-recorded audio path (for AI scenes)

### Session Flow
1. Start session → Create session directory
2. User records dialogue → Save as webm/wav
3. STT processing → Append to records.jsonl
4. TTS generation → Create character voice
5. Render playlist → Concatenate all scenes

## External Dependencies

- **ffmpeg**: Required for audio conversion and concatenation
- **Whisper**: OpenAI's STT model for voice recognition
- **TTS API**: External service for voice transformation (configured via TTS_API_URL)

## File Management

Uses atomic file operations to prevent corruption:
- Temporary file write → atomic rename for JSON data
- JSONL append for session records
- Organized directory structure per session to avoid conflicts