# StoryTime POC

Interactive storytelling application where children read fairy tales with AI and listen to their voice transformed into story characters.

## Quick Start

### Prerequisites
- Python 3.9+
- [uv](https://docs.astral.sh/uv/) package manager
- ffmpeg (for audio processing)
- whisper (for speech-to-text)

### Installation

```bash
# Install dependencies
uv sync

# Start development server
uv run dev
```

### Testing

```bash
# Run all tests
uv run test

# Run specific test file
uv run pytest tests/test_story.py -v
```

## API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
backend/
  app/
    main.py          # FastAPI application
    config.py        # Settings and environment variables
    models.py        # Pydantic schemas
    routes/          # API endpoints
    services/        # Business logic
  data/
    stories/         # Story JSON files
    audio/           # Audio files (AI, user recordings, TTS output)
    sessions/        # Session data
tests/               # Test files
```

## Usage Flow

1. **Start Session**: `POST /api/session/start`
2. **Get Story**: `GET /api/story/tiger_persimmon_kr_v1`
3. **Record Audio**: `POST /api/record/upload`
4. **Process STT**: `POST /api/stt/run`
5. **Generate TTS**: `POST /api/tts/run`
6. **Create Playlist**: `POST /api/render/playlist`
7. **Final Audio**: `POST /api/render/concat`