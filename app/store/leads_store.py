import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from typing import List, Literal, Optional

from app.core.settings import get_settings
from app.models.schemas import LeadCreate, LeadRecord

_lock = Lock()
FieldView = Literal["all", "name", "phone", "gender"]


def _path() -> Path:
    p = Path(get_settings().leads_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def _load_raw() -> List[dict]:
    path = _path()
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def _save_raw(items: List[dict]) -> None:
    path = _path()
    path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def list_leads(view: FieldView = "all") -> List[LeadRecord]:
    with _lock:
        raw = _load_raw()
    records = [LeadRecord(**item) for item in raw]

    if view == "all":
        return records

    # 仅返回对应字段的去重列表（用于管理页分栏展示）
    seen = set()
    filtered: List[LeadRecord] = []
    for r in records:
        key = getattr(r, view) if view != "all" else r.id
        if key in seen:
            continue
        seen.add(key)
        filtered.append(r)
    return filtered


def get_field_values(field: Literal["name", "phone", "gender"]) -> List[str]:
    with _lock:
        raw = _load_raw()
    values = []
    seen = set()
    for item in raw:
        val = str(item.get(field, "")).strip()
        if val and val not in seen:
            seen.add(val)
            values.append(val)
    return values


def add_lead(payload: LeadCreate) -> LeadRecord:
    record = LeadRecord(
        id=str(uuid.uuid4())[:8],
        name=payload.name.strip(),
        phone=payload.phone.strip(),
        gender=payload.gender,
        seat_position=payload.seat_position,
        session_id=payload.session_id,
        note=payload.note,
        created_at=datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
    )
    with _lock:
        items = _load_raw()
        # 同手机号更新而非重复
        items = [i for i in items if i.get("phone") != record.phone]
        items.append(record.model_dump())
        _save_raw(items)
    return record


def delete_lead(lead_id: str) -> bool:
    with _lock:
        items = _load_raw()
        new_items = [i for i in items if i.get("id") != lead_id]
        if len(new_items) == len(items):
            return False
        _save_raw(new_items)
    return True


def export_csv(view: FieldView = "all") -> tuple:
    records = list_leads("all")
    if view == "name":
        rows = get_field_values("name")
        header, lines = "姓名", "\n".join(rows)
        content = f"{header}\n{lines}\n"
        return f"names_{_ts()}.csv", content, len(rows)
    if view == "phone":
        rows = get_field_values("phone")
        header, lines = "手机号", "\n".join(rows)
        content = f"{header}\n{lines}\n"
        return f"phones_{_ts()}.csv", content, len(rows)
    if view == "gender":
        rows = get_field_values("gender")
        header, lines = "性别", "\n".join(rows)
        content = f"{header}\n{lines}\n"
        return f"genders_{_ts()}.csv", content, len(rows)

    lines = ["id,name,phone,gender,seat_position,session_id,note,created_at"]
    for r in records:
        lines.append(
            f"{r.id},{_csv(r.name)},{r.phone},{r.gender},{r.seat_position},"
            f"{_csv(r.session_id or '')},{_csv(r.note or '')},{r.created_at}"
        )
    content = "\n".join(lines) + "\n"
    return f"leads_{_ts()}.csv", content, len(records)


def _csv(val: str) -> str:
    if "," in val or '"' in val:
        return '"' + val.replace('"', '""') + '"'
    return val


def _ts() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")
