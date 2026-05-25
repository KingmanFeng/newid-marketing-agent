import logging
from typing import Optional

import httpx

from app.core.settings import get_settings

logger = logging.getLogger(__name__)

DEFAULT_ASR_MODEL = "FunAudioLLM/SenseVoiceSmall"
MAX_AUDIO_BYTES = 25 * 1024 * 1024  # 25MB，低于平台 50MB 限制


async def transcribe_audio(
    audio_bytes: bytes,
    filename: str = "recording.webm",
    content_type: str = "audio/webm",
    model: Optional[str] = None,
) -> str:
    """调用硅基流动语音转文字（国内可访问）。"""
    settings = get_settings()
    if not settings.siliconflow_api_key:
        raise ValueError(
            "未配置 SILICONFLOW_API_KEY，请在 marketing_agent/.env 中填写硅基流动 API Key"
        )
    if not audio_bytes:
        raise ValueError("音频为空")
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        raise ValueError("录音过长，请控制在 1 分钟以内")

    model_id = model or settings.siliconflow_asr_model or DEFAULT_ASR_MODEL
    url = f"{settings.siliconflow_base_url.rstrip('/')}/audio/transcriptions"

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            url,
            headers={"Authorization": f"Bearer {settings.siliconflow_api_key}"},
            files={"file": (filename, audio_bytes, content_type)},
            data={"model": model_id},
        )

    if response.status_code >= 400:
        detail = response.text[:500]
        logger.error("ASR API error %s: %s", response.status_code, detail)
        if response.status_code == 401:
            raise ValueError("硅基流动 API Key 无效")
        if response.status_code == 402 or "balance" in detail.lower():
            raise ValueError("硅基流动账户余额不足，请充值后再试")
        raise ValueError(f"语音识别失败: {detail}")

    data = response.json()
    text = (data.get("text") or "").strip()
    if not text:
        raise ValueError("未识别到有效语音内容，请靠近麦克风重试")
    return text
