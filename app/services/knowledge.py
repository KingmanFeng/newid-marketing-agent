from functools import lru_cache
from pathlib import Path
from typing import Dict, List

from app.core.settings import get_settings

# 按座位推荐的知识章节关键词
SEAT_SECTION_KEYWORDS: Dict[str, List[str]] = {
    "driver": [
        "人机共驾",
        "驻行泊",
        "行车泊车",
        "端侧大模型",
        "AI用车助手",
        "语音交互",
        "智驾",
        "导航",
        "芯片",
    ],
    "passenger": [
        "听唱一体",
        "杜比",
        "娱乐",
        "AI旅途伙伴",
        "AI情感伴侣",
        "生态应用",
        "手车互联",
        "情景模式",
        "AI智慧桌面",
    ],
    "rear": [
        "娱乐",
        "空间",
        "儿童",
        "杜比",
        "生态应用",
        "AI旅途伙伴",
        "情景模式",
        "小憩",
    ],
}


@lru_cache
def load_knowledge_text() -> str:
    path = Path(get_settings().knowledge_path)
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def _split_sections(text: str) -> List[str]:
    parts = text.split("\n### ")
    if not parts:
        return []
    sections = [parts[0]] if parts[0].strip() else []
    sections.extend("### " + p for p in parts[1:])
    return sections


def retrieve_context(seat_position: str, max_chars: int = 6000) -> str:
    """按座位检索相关知识片段，控制 token 用量。"""
    full = load_knowledge_text()
    if not full:
        return "（知识库未加载，请仅基于通用智能座舱常识回答，并说明需到店了解详情。）"

    keywords = SEAT_SECTION_KEYWORDS.get(seat_position, SEAT_SECTION_KEYWORDS["driver"])
    sections = _split_sections(full)

    scored: List[tuple] = []
    for sec in sections:
        score = sum(1 for kw in keywords if kw in sec)
        if score > 0:
            scored.append((score, sec))

    scored.sort(key=lambda x: -x[0])
    selected = [s for _, s in scored[:12]]
    if not selected:
        selected = sections[:8]

    overview = sections[0][:1200] if sections else ""
    body = "\n\n---\n\n".join(selected)
    context = f"{overview}\n\n---\n\n{body}"
    return context[:max_chars]
