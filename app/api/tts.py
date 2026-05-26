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
