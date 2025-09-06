from pathlib import Path
import json
import os
import tempfile
import shutil
import uuid
from typing import Dict, Any

def ensure_dir(path: Path) -> None:
    """Ensure directory exists, creating parent directories as needed."""
    path.mkdir(parents=True, exist_ok=True)

def atomic_write_json(path: Path, payload: Dict[Any, Any]) -> None:
    """Atomically write JSON data to file using temp file + rename."""
    ensure_dir(path.parent)
    
    with tempfile.NamedTemporaryFile(
        mode="w", 
        delete=False, 
        dir=str(path.parent), 
        encoding="utf-8",
        suffix=".tmp"
    ) as tmp:
        json.dump(payload, tmp, ensure_ascii=False, indent=2)
        tmp_path = Path(tmp.name)
    
    shutil.move(str(tmp_path), str(path))

def append_jsonl(path: Path, obj: Dict[Any, Any]) -> None:
    """Append object as JSON line to JSONL file."""
    ensure_dir(path.parent)
    
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")

def read_json(path: Path) -> Dict[Any, Any]:
    """Read and parse JSON file."""
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def generate_session_id() -> str:
    """Generate unique session ID with timestamp."""
    import time
    timestamp = int(time.time())
    uuid_short = uuid.uuid4().hex[:6]
    return f"sess_{timestamp}_{uuid_short}"

def safe_filename(name: str) -> str:
    """Convert string to safe filename."""
    return "".join(c for c in name if c.isalnum() or c in ("-", "_", ".")).strip()