"""会话记忆：提取、更新、注入提示词。"""

import re
from typing import List, Optional

from app.models.schemas import Gender, SeatPosition
from app.services.lead_extract import extract_name, extract_name_loose
from app.services.prompt import KB_FEATURE_NAMES
from app.store.session_memory import SessionMemory, get_or_create_memory, save_memory

INTEREST_PATTERNS: dict[str, list[str]] = {
    "价格与购车": ["价格", "多少钱", "优惠", "落地", "贷款", "置换", "购买", "订车"],
    "试驾体验": ["试驾", "试开", "到店", "体验店"],
    "音响娱乐": ["音响", "扬声器", "杜比", "音质", "听歌", "唱歌", "音乐"],
    "带娃出行": ["小孩", "儿童", "宝宝", "儿歌", "动画片", "后排"],
    "智驾泊车": ["智驾", "辅助驾驶", "泊车", "自驾", "导航", "高速"],
    "充电续航": ["充电", "续航", "电池", "快充", "桩"],
    "空间舒适": ["空间", "座椅", "空调", "舒适", "腿托", "通风"],
    "手车互联": ["手机", "互联", "投屏", "导航到车", "美团"],
}

CONCERN_PATTERNS: dict[str, list[str]] = {
    "担心价格偏高": ["贵", "预算", "划算"],
    "担心操作复杂": ["复杂", "学不会", "老人"],
    "担心续航不够": ["续航不够", "里程焦虑"],
}

MAX_LIST = 8
MAX_TOPICS = 5
_TOPIC_LEN = 48


def _uniq_append(items: List[str], value: str, limit: int = MAX_LIST) -> None:
    value = value.strip()
    if not value or value in items:
        return
    items.append(value)
    if len(items) > limit:
        del items[0 : len(items) - limit]


def _detect_features(text: str) -> List[str]:
    found: List[str] = []
    for name in KB_FEATURE_NAMES:
        key = name.replace(" ", "")
        if name in text or key in text.replace(" ", ""):
            found.append(name)
    return found


def _detect_interests(text: str) -> List[str]:
    hits: List[str] = []
    for label, kws in INTEREST_PATTERNS.items():
        if any(k in text for k in kws):
            hits.append(label)
    return hits


def _detect_concerns(text: str) -> List[str]:
    hits: List[str] = []
    for label, kws in CONCERN_PATTERNS.items():
        if any(k in text for k in kws):
            hits.append(label)
    return hits


def _topic_snippet(message: str) -> str:
    msg = re.sub(r"\s+", " ", message.strip())
    if len(msg) <= _TOPIC_LEN:
        return msg
    return msg[: _TOPIC_LEN - 1] + "…"


def load_session_memory(
    session_id: str,
    *,
    gender: Gender,
    seat_position: SeatPosition,
) -> SessionMemory:
    return get_or_create_memory(session_id, gender=gender, seat_position=seat_position)


def update_session_memory(
    memory: SessionMemory,
    *,
    user_message: str,
    assistant_reply: str,
    gender: Gender,
    seat_position: SeatPosition,
) -> SessionMemory:
    memory.gender = gender
    memory.seat_position = seat_position
    memory.turn_count += 1

    name = extract_name(user_message) or extract_name_loose(user_message)
    if name and name not in ("待补充",):
        memory.user_name = name

    for interest in _detect_interests(user_message):
        _uniq_append(memory.interests, interest)

    for concern in _detect_concerns(user_message):
        _uniq_append(memory.user_concerns, concern)

    for feat in _detect_features(user_message) + _detect_features(assistant_reply):
        _uniq_append(memory.discussed_features, feat)

    snippet = _topic_snippet(user_message)
    if snippet:
        _uniq_append(memory.recent_user_topics, snippet, limit=MAX_TOPICS)

    save_memory(memory)
    return memory


def format_memory_block(memory: Optional[SessionMemory]) -> str:
    if not memory or memory.turn_count == 0:
        return "（新会话，尚无历史记忆）"

    lines: List[str] = []
    if memory.user_name:
        lines.append(f"- 客户姓名（对话中提取）：{memory.user_name}，可自然称呼，勿生硬重复。")
    lines.append(f"- 已对话轮次：约 {memory.turn_count} 轮")
    if memory.interests:
        lines.append(f"- 关心方向：{'、'.join(memory.interests)}")
    if memory.user_concerns:
        lines.append(f"- 流露过的顾虑：{'、'.join(memory.user_concerns)}")
    if memory.discussed_features:
        lines.append(
            f"- 已聊过的功能：{'、'.join(memory.discussed_features)}"
            "（再次提起时换角度深入一句即可，勿整段重复介绍）"
        )
    if memory.recent_user_topics:
        lines.append(f"- 近期问过：{'；'.join(memory.recent_user_topics[-3:])}")

    lines.append(
        "- 使用记忆的方式：像熟人续聊一样承接上文，**不要**说「根据记录」「我记得您说过」等机器人口吻。"
    )
    return "\n".join(lines)
