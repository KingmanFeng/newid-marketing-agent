import asyncio
import io
import logging
import re
from typing import Optional

from app.config.voices import DEFAULT_VOICE, TTS_VOICES

logger = logging.getLogger(__name__)

_VOICE_IDS = {v.id for v in TTS_VOICES}


def resolve_voice(voice: Optional[str]) -> str:
    if not voice:
        return DEFAULT_VOICE
    v = voice.strip()
    if v in _VOICE_IDS:
        return v
    for opt in TTS_VOICES:
        if opt.id.lower() == v.lower() or opt.name == v:
            return opt.id
    logger.warning("未知音色 %r，使用默认 %s", voice, DEFAULT_VOICE)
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


async def synthesize_speech(
    text: str,
    voice: Optional[str] = None,
    *,
    retries: int = 2,
) -> tuple[bytes, str]:
    """使用 edge-tts 合成 MP3，返回 (音频字节, 实际使用的音色 ID)。"""
    import edge_tts

    speech = prepare_speech_text(text)
    if not speech:
        raise ValueError("无可播报内容")

    voice_id = resolve_voice(voice)
    retry_n = 1 if len(speech) < 80 else 2
    last_error: Optional[Exception] = None

    for attempt in range(retry_n):
        try:
            communicate = edge_tts.Communicate(speech, voice_id)
            buffer = io.BytesIO()
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    buffer.write(chunk["data"])
            audio = buffer.getvalue()
            if len(audio) < 128:
                raise ValueError("语音合成返回数据过短")
            return audio, voice_id
        except Exception as e:
            last_error = e
            logger.warning(
                "TTS 尝试 %s/%s 失败 voice=%s: %s",
                attempt + 1,
                retry_n,
                voice_id,
                e,
            )
            if attempt + 1 < retry_n:
                await asyncio.sleep(0.4 * (attempt + 1))

    assert last_error is not None
    raise last_error
