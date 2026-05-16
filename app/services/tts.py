import io
import logging
import re
from typing import Optional

from app.config.voices import DEFAULT_VOICE, TTS_VOICES

logger = logging.getLogger(__name__)

_VOICE_IDS = {v.id for v in TTS_VOICES}


def resolve_voice(voice: Optional[str]) -> str:
    if voice and voice in _VOICE_IDS:
        return voice
    return DEFAULT_VOICE


def prepare_speech_text(text: str, max_len: int = 600) -> str:
    """清理文本，控制播报长度。"""
    if not text:
        return ""
    t = text.strip()
    t = re.sub(r"[#*_`>\[\]]+", "", t)
    t = re.sub(r"[\n\r]+", "。", t)
    t = re.sub(r"[。！？!?]{2,}", "。", t)
    t = re.sub(r"\s+", "", t)
    if len(t) > max_len:
        cut = t[:max_len]
        last = max(cut.rfind("。"), cut.rfind("！"), cut.rfind("？"), cut.rfind("，"))
        if last > max_len // 2:
            t = cut[: last + 1]
        else:
            t = cut
        t += "。更多详情请看屏幕文字。"
    return t


async def synthesize_speech(text: str, voice: Optional[str] = None) -> bytes:
    """使用开源 edge-tts 合成 MP3。"""
    import edge_tts

    speech = prepare_speech_text(text)
    if not speech:
        raise ValueError("无可播报内容")

    voice_id = resolve_voice(voice)
    communicate = edge_tts.Communicate(speech, voice_id)
    buffer = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            buffer.write(chunk["data"])
    audio = buffer.getvalue()
    if not audio:
        raise ValueError("语音合成失败")
    return audio
