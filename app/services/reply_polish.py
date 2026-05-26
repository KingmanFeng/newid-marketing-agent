"""轻量回复润色：去掉常见 AI 套话痕迹（保留事实）。"""

import re

# (pattern, replacement) — 按顺序应用
_REPLACEMENTS: list[tuple[str, str]] = [
    (r"值得一提的是[,，]?", ""),
    (r"综上所述[,，]?", ""),
    (r"不仅如此[,，]?", ""),
    (r"与此同时[,，]?", ""),
    (r"全方位", "各方面"),
    (r"旨在", "主要是"),
    (r"赋能", "带动"),
    (r"打造", "做出"),
    (r"极致体验", "用起来挺顺手"),
    (r"贴心呵护", "用着省心"),
    (r"独一无二", "比较少见"),
    (r"为您详细介绍", "跟您说说"),
    (r"为您介绍", "跟您说说"),
    (r"很高兴为您", "跟您"),
    (r"您可以通过喊[：:]", "您喊一声："),
    (r"进行体验[。.]?", "试试。"),
    (r"方便留个姓名和手机号吗[？?]我帮您登记[,，]专属顾问尽快联系您[～~。]?",
     "要是方便，留个姓名和手机号，我让顾问跟您对接。"),
    (r"方便留个姓名和手机号吗", "方便的话留个姓名和手机号"),
    (r"专属顾问尽快联系您", "顾问尽快联系您"),
    (r"NEWID 核心亮点一览[：:]", "这车座舱里我比较想跟您提几样："),
    (r"啊哦，这个知识我还没有学会", "这个我手头资料里还没写细"),
]

_CN_PARENS = re.compile(r"（[^）]*）")
_EN_PARENS = re.compile(r"\([^)]*\)")
_PUNCT_GLUE = re.compile(r"[,，]{2,}|[,，]。")
_MULTI_SPACE = re.compile(r"[ \t]{2,}")
_MULTI_NL = re.compile(r"\n{3,}")


def _strip_parentheses(text: str) -> str:
    out = _CN_PARENS.sub("", text)
    out = _EN_PARENS.sub("", out)
    out = re.sub(r"\s+([,，。！？；])", r"\1", out)
    out = _PUNCT_GLUE.sub("，", out)
    return out


def polish_reply(text: str) -> str:
    if not text or not text.strip():
        return text

    out = text.strip()
    for pattern, repl in _REPLACEMENTS:
        out = re.sub(pattern, repl, out)

    out = _strip_parentheses(out)
    out = _MULTI_SPACE.sub(" ", out)
    out = _MULTI_NL.sub("\n\n", out)
    return out.strip()
