import re
from typing import Optional, Tuple

PHONE_RE = re.compile(r"(?<!\d)(1[3-9]\d{9})(?!\d)")

NAME_PATTERNS = [
    re.compile(r"(?:我叫|我是|姓名[是为：:]*|名字[是为：:]*)\s*([^\s，,。.!！?？\d]{2,8})"),
    re.compile(r"^([^\s，,。.!！?？\d]{2,4})\s*[,，]\s*1[3-9]\d{9}"),
    re.compile(r"^([^\s，,。.!！?？\d]{2,4})\s+1[3-9]\d{9}"),
    re.compile(r"1[3-9]\d{9}\s*[,，]\s*([^\s，,。.!！?？\d]{2,4})"),
    re.compile(r"1[3-9]\d{9}\s+([^\s，,。.!！?？\d]{2,4})"),
    re.compile(
        r"(?:姓名|名字)[是为：:]*\s*([^\s，,。.!！?？\d]{2,8})"
        r".{0,30}?1[3-9]\d{9}"
    ),
    re.compile(
        r"1[3-9]\d{9}.{0,15}?(?:姓名|名字|叫)[是为：:]*\s*([^\s，,。.!！?？\d]{2,8})"
    ),
]

LOOSE_NAME_RE = re.compile(r"^[\u4e00-\u9fa5]{2,4}$")
PENDING_NAME = "待补充"


def normalize_text_for_phone(text: str) -> str:
    """去掉手机号中常见分隔符，便于匹配。"""
    return re.sub(r"[\s\-－—()（）]", "", text)


def extract_phone(text: str) -> Optional[str]:
    normalized = normalize_text_for_phone(text)
    m = PHONE_RE.search(normalized)
    return m.group(1) if m else None


def extract_name(text: str) -> Optional[str]:
    stripped = text.strip()
    for pat in NAME_PATTERNS:
        m = pat.search(stripped)
        if m:
            name = m.group(1).strip()
            if name and not PHONE_RE.fullmatch(name) and name != PENDING_NAME:
                return name
    return None


def extract_name_loose(text: str) -> Optional[str]:
    t = text.strip()
    if LOOSE_NAME_RE.match(t):
        return t
    return None


def extract_lead_from_message(text: str) -> Tuple[Optional[str], Optional[str]]:
    phone = extract_phone(text)
    name = extract_name(text) or extract_name_loose(text)
    if name == PENDING_NAME:
        name = None
    return name, phone


def should_prompt_lead(message_count: int, last_user_text: str) -> bool:
    interest_keywords = [
        "价格",
        "多少钱",
        "优惠",
        "试驾",
        "购买",
        "订车",
        "落地",
        "对比",
        "怎么样",
        "值得",
        "预约",
    ]
    has_interest = any(k in last_user_text for k in interest_keywords)
    return message_count >= 4 and has_interest
