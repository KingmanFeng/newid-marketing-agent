from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Set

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
        "语音体验",
        "你好大众",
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
        "扬声器",
        "USB",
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
        "USB",
        "扬声器",
    ],
}

# 用户问题常见词 → 用于从全库检索相关章节（含硬件/参数类）
QUERY_TOPIC_KEYWORDS: List[str] = [
    "扬声器",
    "音响",
    "喇叭",
    "杜比",
    "头枕",
    "7.1.4",
    "USB",
    "充电口",
    "无线充电",
    "100W",
    "60W",
    "Multi HUB",
    "芯片",
    "联发科",
    "8676",
    "AR-HUD",
    "ARHUD",
    "PHUD",
    "全景屏",
    "娱乐屏",
    "魔术屏",
    "后视镜",
    "价格",
    "上市",
    "续航",
    "屏幕",
    "桌面",
    "语音",
    "导航",
    "泊车",
    "智驾",
    "出行管家",
    "用车助手",
    "旅途伙伴",
    "情感伴侣",
    "娱乐",
    "应用",
    "手车互联",
    "CarPlay",
    "HiCar",
    "情景模式",
    "哨兵",
    "千里眼",
    "远程控车",
    "OTA",
    "MT8676",
    "CEA1.x",
    "FID",
    "仪表",
    "方言",
    "音色",
    "车外",
    "喊话",
    "BYOD",
    "拓展屏",
    "Carlink",
    "OMS",
    "DMS",
    "K歌",
    "播放器",
]

# 始终保留的章节标记（硬件配置、速查、语音体验等）
ALWAYS_INCLUDE_MARKERS = (
    "[硬件配置]",
    "[速查]",
    "语音体验示范",
)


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


def _extract_query_keywords(user_message: str) -> Set[str]:
    """从用户问题中提取与知识库匹配的关键词。"""
    msg = (user_message or "").strip()
    if not msg:
        return set()
    found = {kw for kw in QUERY_TOPIC_KEYWORDS if kw in msg}
    # 2～4 字中文片段（简易覆盖「充电口数量」等未列词）
    for length in (4, 3, 2):
        for i in range(len(msg) - length + 1):
            frag = msg[i : i + length]
            if frag.isascii():
                continue
            found.add(frag)
    return found


def retrieve_context(
    seat_position: str,
    user_message: str = "",
    max_chars: int = 7500,
) -> str:
    """按座位 + 用户问题检索相关知识片段。"""
    full = load_knowledge_text()
    if not full:
        return (
            "（知识库未加载。凡与 NEWID、车辆、配置、价格、政策相关的问题，"
            "一律不要编造或凭常识作答，请回复：啊哦，这个知识我还没有学会，"
            "建议您向店内销售顾问咨询，会得到最准确的答复。）"
        )

    seat_keywords = SEAT_SECTION_KEYWORDS.get(
        seat_position, SEAT_SECTION_KEYWORDS["driver"]
    )
    query_keywords = _extract_query_keywords(user_message)
    sections = _split_sections(full)

    scored: List[tuple] = []
    for sec in sections:
        seat_score = sum(1 for kw in seat_keywords if kw in sec)
        query_hits = sum(1 for kw in query_keywords if kw in sec)
        query_score = query_hits * 2
        if any(marker in sec for marker in ALWAYS_INCLUDE_MARKERS):
            seat_score += 1
        total = seat_score + query_score
        if total > 0:
            scored.append((total, sec))

    scored.sort(key=lambda x: -x[0])

    selected: List[str] = []
    seen: Set[int] = set()
    for _, sec in scored:
        sid = id(sec)
        if sid in seen:
            continue
        seen.add(sid)
        selected.append(sec)
        if len(selected) >= 14:
            break

    if not selected:
        selected = sections[:10]

    # 确保硬件配置章节在用户问参数/接口时能被注入
    hardware_hints = {
        "扬声器", "音响", "喇叭", "USB", "充电口", "无线充电",
        "100W", "60W", "AR-HUD", "ARHUD", "PHUD", "全景屏", "娱乐屏",
        "魔术屏", "后视镜", "芯片", "联发科", "8676",
    }
    if query_keywords & hardware_hints:
        for sec in sections:
            if "[硬件配置]" in sec and sec not in selected:
                selected.insert(0, sec)
                break

    overview = sections[0][:1000] if sections else ""
    body = "\n\n---\n\n".join(selected)
    context = f"{overview}\n\n---\n\n{body}"
    return context[:max_chars]
