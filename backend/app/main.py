from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.config import settings
from app.routes import story, session, record, tts, render

app = FastAPI(
    title="StoryTime POC API",
    description="Interactive storytelling API for children - AI-powered voice reading and transformation",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

data_path = Path(settings.DATA_DIR)
data_path.mkdir(exist_ok=True)

if (data_path / "audio").exists():
    app.mount("/audio", StaticFiles(directory=str(data_path / "audio")), name="audio")

app.include_router(story.router, prefix="/api", tags=["story"])
app.include_router(session.router, prefix="/api", tags=["session"])
app.include_router(record.router, prefix="/api", tags=["record"])
app.include_router(tts.router, prefix="/api", tags=["tts"])
app.include_router(render.router, prefix="/api", tags=["render"])

@app.get("/")
async def root():
    return {
        "message": "StoryTime POC API",
        "docs": "/docs",
        "version": "0.1.0"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)