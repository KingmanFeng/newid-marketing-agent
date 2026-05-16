"""同一会话内合并多轮对话中的姓名与手机号，凑齐或仅有手机号时写入留资库。"""

from threading import Lock
from typing import Dict, Optional

from app.models.schemas import Gender, LeadCreate, LeadRecord, SeatPosition
from app.services.lead_extract import PENDING_NAME, extract_lead_from_message, extract_name_loose
from app.store.leads_store import add_lead

_lock = Lock()
_pending: Dict[str, Dict[str, str]] = {}


def capture_lead_from_message(
    message: str,
    session_id: str,
    gender: Gender,
    seat_position: SeatPosition,
) -> Optional[LeadRecord]:
    """
    从单条消息提取姓名/手机，与会话缓存合并。
    - 仅有手机号时也会落库（姓名显示为「待补充」，后续可更新）
    - 姓名+手机齐全时正常落库
    """
    name, phone = extract_lead_from_message(message)
    if not name:
        loose = extract_name_loose(message)
        if loose and not phone:
            name = loose

    if not name and not phone:
        return None

    with _lock:
        state = _pending.setdefault(session_id, {})
        if name:
            state["name"] = name
        if phone:
            state["phone"] = phone

        phone_val = state.get("phone")
        if not phone_val:
            return None

        display_name = state.get("name") or PENDING_NAME
        record = add_lead(
            LeadCreate(
                name=display_name,
                phone=phone_val,
                gender=gender,
                seat_position=seat_position,
                session_id=session_id,
                note="对话自动提取",
            )
        )
        if state.get("name"):
            _pending.pop(session_id, None)
        return record


def peek_session_lead(session_id: str) -> Dict[str, str]:
    with _lock:
        return dict(_pending.get(session_id, {}))
