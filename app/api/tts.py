import logging
from typing import List, Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.config.voices import TTS_VOICES, VoiceOption
from app.services.tts import prepare_speech_text, synthesize_speech

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/tts", tags=["tts"])


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=3000)
    voice: str = Field(
        ...,
        min_length=3,
        max_length=64,
        description="Edge-TTS 音色 ID，须与 /tts/voices 列表一致",
    )


class TTSWarmupRequest(BaseModel):
    voice: str = Field(..., min_length=3, max_length=64)


@router.get("/voices", response_model=List[VoiceOption])
def list_voices() -> List[VoiceOption]:
    return TTS_VOICES


@router.post("")
async def text_to_speech(req: TTSRequest):
    try:
        audio, voice_id = await synthesize_speech(req.text, req.voice)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        logger.exception("TTS failed voice=%s", req.voice)
        raise HTTPException(status_code=502, detail=f"语音合成失败: {e}") from e

    return Response(
        content=audio,
        media_type="audio/mpeg",
        headers={
            "Cache-Control": "no-store",
            "X-Voice-Id": voice_id,
        },
    )


@router.post("/warmup")
async def tts_warmup(req: TTSWarmupRequest):
    """页面加载时预热 Edge-TTS 连接，缩短首句合成延迟。"""
    try:
        await synthesize_speech("您好", req.voice, retries=1)
    except Exception as e:
        logger.debug("TTS warmup skipped: %s", e)
    return {"ok": True, "voice": req.voice}
