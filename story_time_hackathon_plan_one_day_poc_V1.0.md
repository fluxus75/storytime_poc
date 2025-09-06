# StoryTime One‑Day Hackathon — Prototype Plan (POC)

> 목적: 아이가 **AI와 함께 특정 동화(호랑이와 곶감)**를 읽고, 다 읽은 뒤 **아이 목소리가 캐릭터(아이 역할)로 변조된 오디오**를 재생해 주는 2단계 프로토타입을 **하루(원데이) 해커톤**으로 완성. 이번 시나리오는 **4개 씬(scene)** 으로 구성되며, **호랑이·엄마·나래이션** 3개의 캐릭터가 등장하고, **아이(user)는 호랑이 대사를 직접 읽는 역할**을 담당.

---

## 0) 성공 기준 (Demo‑ready Definition)
- [ ] **2단계 플로우 데모**: (1) AI와 함께 읽기 → (2) 캐릭터 목소리로 듣기
- [ ] **씬 단위 진행**: AI 씬=저장 음원 자동 재생, USER 씬=아이 음성 녹음(STT 처리) → EPD 후 3초 대기 → 자동 전환
- [ ] **아이 음성 원본(webm/wav)** + **STT 텍스트** 파일 저장
- [ ] (2단계) 전체 씬 이어듣기 (AI 씬=저장 음원, USER 씬=서버 TTS API 변환)

---

## 1) 전체 사용자 흐름 (User Flow)
1. 동화 선택(호랑이와 곶감) → "시작"
2. Scene #1 (나래이션, AI) → 저장 음원 재생 → 종료 후 3초 → Scene #2
3. Scene #2 (엄마, AI) → 저장 음원 재생 → 종료 후 3초 → Scene #3
4. Scene #3 (호랑이, USER) → 1초 후 mic open + 인디케이터 → 아이가 읽으면 문장 하이라이트 → 읽기 종료 후 3초 → Scene #4
5. Scene #4 (나래이션, AI) → 저장 음원 재생 → 종료 후 (2단계) 이어듣기 CTA 노출
6. **2단계**: 전체 씬 이어듣기 (AI 씬=저장 음원, USER 씬=STT 텍스트 기반 TTS 결과)

---

## 2) 아키텍처 개요
```mermaid
flowchart LR
  subgraph Client[Web/App Frontend]
    UI[React UI\nScene Controller]
    Mic[Web Audio + getUserMedia]
    VAD[Local VAD/EPD]
    Player[Audio Player]
  end

  subgraph Server[Backend]
    API[REST API]
    STT[STT Worker]
    TTS[TTS Proxy]
    Store[(Object Storage\n/ File System)]
    Files[(JSON/Flat Files)]
    Concat[Audio Concat]
  end

  UI <--> API
  Mic --> API
  Player --> API
  API --> Store
  API --> Files
  API --> STT
  API --> TTS
  STT --> Files
  TTS --> Store
  Concat --> Store
  API --> Concat
```

---

## 3) 데이터 모델
### 3.1 동화/씬 스키마 (예시 JSON)
```json
{
  "story_id": "tiger_persimmon_kr_v1",
  "title": "호랑이와 곶감",
  "language": "ko-KR",
  "scenes": [
    {
      "scene_id": 1,
      "role": "narration",
      "speaker_type": "AI",
      "character_voice_id": "narr01",
      "text": "호랑이는 산 아래 집으로 살금살금 내려갔어요. 문틈으로 소리가 들렸어요",
      "ai_audio_url": "/audio/ai/narration/scene1.mp3"
    },
        {
      "scene_id": 2,
      "role": "mother",
      "speaker_type": "AI",
      "character_voice_id": "mother01",
      "text": "우리 아가~ 울지 마~ 울면 호랑이 온다~",
      "ai_audio_url": "/audio/ai/mother/scene2.mp3"
    },
    {
      "scene_id": 3,
      "role": "tiger",
      "speaker_type": "USER",
      "character_voice_id": "tiger01",
      "text": "헉! 나를 무서워하지도 않아? 이 집 아기는 용감하군!"
    },
    {
      "scene_id": 4,
      "role": "narration",
      "speaker_type": "AI",
      "character_voice_id": "narr01",
      "text": "그때 엄마가 다시 말했어요.",
      "ai_audio_url": "/audio/ai/narration/scene4.mp3"
    }
  ]
}
```
- **캐릭터 정의**: `narration`(AI), `mother`(AI), `tiger`(USER)

### 3.2 사용자 읽기 기록 (파일 저장)
```json
{
  "session_id": "sess_20250902_101500_abc",
  "story_id": "tiger_persimmon_kr_v1",
  "user_id": "demo_user",
  "records": [
    {
      "scene_id": 3,
      "raw_audio_url": "/audio/user/sess_.../scene3.wav",
      "stt_text": "곶감 하나 주면 안 잡아먹지.",
      "stt_confidence": 0.91,
      "status": "done"
    }
  ]
}
```

---

## 5) API 설계 (파일 기반)
- `GET /api/story/:story_id` → 씬 목록(JSON)
- `POST /api/session/start` → `{ session_id }` (세션 폴더 생성)
- `POST /api/record/upload` → `{ raw_audio_url }` (파일 저장)
- `POST /api/stt/run` → STT 결과 JSON 파일 업데이트
- `POST /api/tts/run` → USER 씬의 STT 텍스트로 TTS 생성 파일 반환
- `POST /api/render/playlist` → AI/USER 씬 경로 취합 후 JSON 저장
- `POST /api/render/concat` → ffmpeg로 최종 concat 파일 생성

---

## 7) 파일 구조 (제안)
```
storytime-poc/
  frontend/
    src/
      components/
      pages/
      store/
      audio/
      utils/
  backend/
    src/
      routes/
      services/
      workers/
    data/
      stories/tiger_persimmon_kr_v1.json
      audio/
        ai/narration/scene1.mp3
        ai/mother/scene2.mp3
        ai/narration/scene4.mp3
        user/{session_id}/scene3.wav
        tts/{session_id}/scene3.mp3
        renders/{render_id}.mp3
      sessions/
        {session_id}/records.json
        {session_id}/playlist.json
```

---

### 결론
이번 POC에서는 **4개 씬, 3개의 캐릭터(나래이션·엄마·호랑이)**를 구성하며, **아이(User)가 호랑이 대사를 직접 읽는 방식**으로 시나리오를 구현합니다. 데이터 저장은 **파일 기반(JSON)**으로 처리하며, 해커톤 시연에 최적화된 단순 구조로 설계합니다.

---

# Backend (FastAPI) — Detailed Design

## 1) 디렉터리 구조
```
backend/
  app/
    main.py
    config.py
    deps.py
    models.py          # Pydantic 스키마
    routes/
      story.py        # GET /api/story/:story_id
      session.py      # POST /api/session/start
      record.py       # POST /api/record/upload, POST /api/stt/run
      tts.py          # POST /api/tts/run
      render.py       # POST /api/render/playlist, /api/render/concat
    services/
      fileio.py       # 안전한 파일 쓰기(tmp→rename), 경로 유틸
      stt_service.py  # Whisper 호출 래퍼
      tts_service.py  # 서버 TTS API 프록시
      audio.py        # ffmpeg 변환/concat
  data/
    stories/          # story_tiger_persimmon_kr_v1.json
    audio/
      ai/...
      user/{session_id}/...
      tts/{session_id}/...
      renders/...
    sessions/
      {session_id}/records.jsonl
      {session_id}/playlist.json
```

## 2) 의존성 (requirements.txt)
```
fastapi
uvicorn[standard]
pydantic
python-multipart
jinja2
httpx
soundfile
```
> ffmpeg는 시스템에 설치되어 있어야 합니다.

## 3) 설정 (config.py 예시)
```python
from pydantic import BaseModel
import os

class Settings(BaseModel):
    DATA_DIR: str = os.getenv("DATA_DIR", "./data")
    TTS_API_URL: str = os.getenv("TTS_API_URL", "http://localhost:5001/tts")
    WHISPER_CLI: str = os.getenv("WHISPER_CLI", "whisper")  # or path to binary

settings = Settings()
```

## 4) 스키마 (models.py 요약)
```python
from pydantic import BaseModel
from typing import List, Optional

class Scene(BaseModel):
    scene_id: int
    role: str               # narration | mother | tiger
    speaker_type: str       # AI | USER
    character_voice_id: str
    text: str
    ai_audio_url: Optional[str] = None

class Story(BaseModel):
    story_id: str
    title: str
    language: str
    scenes: List[Scene]

class SessionStartRes(BaseModel):
    session_id: str

class RecordUploadRes(BaseModel):
    raw_audio_url: str

class STTReq(BaseModel):
    session_id: str
    scene_id: int
    raw_audio_url: str

class STTRes(BaseModel):
    stt_text: str
    confidence: float

class TTSReq(BaseModel):
    session_id: str
    scene_id: int
    text: str
    voice_id: str

class TTSRes(BaseModel):
    tts_url: str

class RenderConcatReq(BaseModel):
    playlist: list

class RenderConcatRes(BaseModel):
    concat_url: str
```

## 5) 핵심 유틸(fileio.py) — 원자적 쓰기
```python
from pathlib import Path
import json, os, tempfile, shutil

DATA = Path("data")

def atomic_write_json(path: Path, payload: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", delete=False, dir=str(path.parent), encoding="utf-8") as tmp:
        json.dump(payload, tmp, ensure_ascii=False, indent=2)
        tmp_path = Path(tmp.name)
    shutil.move(str(tmp_path), str(path))

def append_jsonl(path: Path, obj: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "
")
```

## 6) 엔드포인트 요약
- `GET /api/story/{story_id}`: 스토리 JSON 로드 (4씬)
- `POST /api/session/start` → `{session_id}` 생성(타임스탬프 기반)
- `POST /api/record/upload` (multipart) → 파일 저장 `/data/audio/user/{session}/scene{n}.webm` 반환
- `POST /api/stt/run` → webm→wav 변환 → Whisper 실행 → `records.jsonl` append
- `POST /api/tts/run` → 서버 TTS API 프록시 호출 → `/data/audio/tts/{session}/scene{n}.mp3` 저장
- `POST /api/render/playlist` → AI/USER 씬 경로 취합해 `playlist.json` 저장
- `POST /api/render/concat` → ffmpeg concat → 최종 mp3 경로 반환

## 7) FastAPI 스니펫(main.py)
```python
from fastapi import FastAPI, UploadFile, File, Form
from pathlib import Path
import time, uuid, subprocess, json
from app.models import *
from app.config import settings
from app.services.fileio import atomic_write_json, append_jsonl

app = FastAPI(title="StoryTime POC API")

@app.get("/api/story/{story_id}", response_model=Story)
async def get_story(story_id: str):
    p = Path(settings.DATA_DIR)/"stories"/f"{story_id}.json"
    return json.loads(p.read_text(encoding="utf-8"))

@app.post("/api/session/start", response_model=SessionStartRes)
async def session_start():
    sid = f"sess_{int(time.time())}_{uuid.uuid4().hex[:6]}"
    (Path(settings.DATA_DIR)/"sessions"/sid).mkdir(parents=True, exist_ok=True)
    return {"session_id": sid}

@app.post("/api/record/upload", response_model=RecordUploadRes)
async def record_upload(session_id: str = Form(...), scene_id: int = Form(...), audio: UploadFile = File(...)):
    out = Path(settings.DATA_DIR)/"audio"/"user"/session_id
    out.mkdir(parents=True, exist_ok=True)
    path = out/f"scene{scene_id}.webm"
    with open(path, "wb") as f:
        f.write(await audio.read())
    return {"raw_audio_url": f"/audio/user/{session_id}/scene{scene_id}.webm"}

@app.post("/api/stt/run", response_model=STTRes)
async def stt_run(req: STTReq):
    # webm -> wav
    data_dir = Path(settings.DATA_DIR)
    webm_path = data_dir/req.raw_audio_url.lstrip("/")
    wav_path = webm_path.with_suffix(".wav")
    cmd = ["ffmpeg", "-y", "-i", str(webm_path), "-ar", "16000", "-ac", "1", str(wav_path)]
    subprocess.run(cmd, check=True)
    # Whisper CLI (placeholder)
    # Example: whisper out.wav --language ko --model small --output_format txt
    txt_path = wav_path.with_suffix(".txt")
    wcmd = [settings.WHISPER_CLI, str(wav_path), "--language", "ko", "--model", "small", "--output_format", "txt"]
    subprocess.run(wcmd, check=True)
    stt_text = txt_path.read_text(encoding="utf-8").strip()
    # Save record
    rec = {"scene_id": req.scene_id, "raw_audio_url": req.raw_audio_url, "stt_text": stt_text, "confidence": 0.9}
    rec_path = data_dir/"sessions"/req.session_id/"records.jsonl"
    append_jsonl(rec_path, rec)
    return {"stt_text": stt_text, "confidence": 0.9}
```

> 나머지 라우트(`tts.run`, `render.playlist`, `render.concat`)는 동일한 패턴으로 구현.

## 8) ffmpeg 예시
```
# concat.txt 생성 예시
file '/path/ai/scene1.mp3'
file '/path/tts/session/scene3.mp3'
file '/path/ai/scene2.mp3'
file '/path/ai/scene4.mp3'

# 실행
ffmpeg -y -f concat -safe 0 -i concat.txt -c copy /data/audio/renders/{render_id}.mp3
```

---

# UI Layout — 상세 스펙 & Figma Draft 가이드

## 1) 레이아웃 구조 (1280×720 기준)
- **좌측 720×640**: 이미지 영역(라운드 24px, 배경 #E3E7EF)
- **우측 카드 440×640**: 텍스트 + 컨트롤 (라운드 24px, 흰색 카드)
- 텍스트 영역: 카드 상단 400×240 (라운드 16px, 배경 #F4F6FA)
- 컨트롤 영역: 카드 하단 400×160 (라운드 16px)
- 상태 배지: 카드 우상단 48×24 (색 #656EE3)

## 2) 상태별 UI
- **AI_PLAYING**: 마이크 꺼짐, 진행 바 노출, "장면 종료 후 3초 자동 전환" 안내
- **USER_READY (1s)**: "듣고 있어요" 배지 등장 + 마이크 on 애니메이션
- **LISTENING**: 문장 하이라이트(읽은 문장 컬러 변경), 무음 3초 타이머
- **PAUSED**: 마이크 off, **"계속 읽기" 버튼** 노출 → 클릭 시 LISTENING 복귀
- **USER_COOLDOWN (3s)**: 다음 씬 전환 알림

## 3) Figma Draft (SVG 임포트)
- 아래 압축파일을 Figma에서 **File → Place image**로 삽입하면 프레임 초안으로 사용 가능합니다.
  - `storytime_figma_wires_and_json.zip` 안에: `figma_wire_ai_play.svg`, `figma_wire_listening_pause.svg`, 스토리 JSON 템플릿 포함
- 텍스트 스타일: Title 28/Bold, Body 16/Regular, Badge 14/SemiBold
- 오토레이아웃 권장: 우측 카드(수직 방향, Gap 16), 텍스트/컨트롤 각 카드(패딩 16)

## 4) React 컴포넌트 구조 (프론트)
```
src/
  components/
    SceneView.tsx        # 텍스트/컨트롤/상태 표시
    AudioManager.ts      # preload/play/stop/ducking
    MicIndicator.tsx     # 듣고 있어요/paused
    ProgressBar.tsx
  store/
    useSceneStore.ts     # currentScene, timers, mode(AI|USER)
```

### SceneView 핵심 로직 요약
- AI 씬: `AudioManager.play(ai_audio_url)` → onended → 3초 타이머 후 `nextScene()`
- USER 씬: 1초 후 `openMic()` → VAD/EPD로 종료 감지 → 3초 후 `nextScene()`
- 무음 3초: `pauseMic()` + "계속 읽기" 버튼 → 클릭 시 `resumeMic()`

---

## 산출물(파일) 안내
- 스토리 JSON 템플릿 & Figma용 SVG 와이어프레임: **[Download the ZIP](sandbox:/mnt/data/storytime_figma_wires_and_json.zip)**
- JSON만 필요하면: **[story_tiger_persimmon_kr_v1_template.json](sandbox:/mnt/data/story_tiger_persimmon_kr_v1_template.json)**

---

### 다음 단계
1) 업로드하신 4개 씬 텍스트를 JSON 템플릿에 반영
2) AI 씬용 mp3 경로 배치
3) FastAPI 스켈레톤 실행 → 업로드/STT → TTS → concat 흐름 점검
4) Figma에서 SVG 임포트 후 스타일 보정 및 컴포넌트화

