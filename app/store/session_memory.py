"""会话记忆持久化（按 session_id 存储）。"""

import json
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from typing import Dict, List, Optional

from pydantic import BaseModel, Field

from app.core.settings import get_settings
from app.models.schemas import Gender, SeatPosition

_lock = Lock()


class SessionMemory(BaseModel):
    session_id: str
    gender: Gender = "unknown"
    seat_position: SeatPosition = "driver"
    turn_count: int = 0
    user_name: Optional[str] = None
    interests: List[str] = Field(default_factory=list)
    discussed_features: List[str] = Field(default_factory=list)
    user_concerns: List[str] = Field(default_factory=list)
    recent_user_topics: List[str] = Field(default_factory=list)
    updated_at: str = ""

    def touch(self) -> None:
        self.updated_at = datetime.now(timezone.utc).isoformat()


def _path() -> Path:
    p = Path(get_settings().memory_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def _load_all() -> Dict[str, dict]:
    path = _path()
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def _save_all(data: Dict[str, dict]) -> None:
    _path().write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def get_memory(session_id: str) -> Optional[SessionMemory]:
    with _lock:
        raw = _load_all().get(session_id)
    if not raw:
        return None
    return SessionMemory(**raw)


def get_or_create_memory(
    session_id: str,
    *,
    gender: Gender,
    seat_position: SeatPosition,
) -> SessionMemory:
    with _lock:
        data = _load_all()
        raw = data.get(session_id)
        if raw:
            mem = SessionMemory(**raw)
            mem.gender = gender
            mem.seat_position = seat_position
            return mem
        mem = SessionMemory(
            session_id=session_id,
            gender=gender,
            seat_position=seat_position,
        )
        mem.touch()
        data[session_id] = mem.model_dump()
        _save_all(data)
        return mem


def save_memory(memory: SessionMemory) -> None:
    memory.touch()
    with _lock:
        data = _load_all()
        data[memory.session_id] = memory.model_dump()
        _save_all(data)
