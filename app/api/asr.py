import logging

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

from app.services.asr import MAX_AUDIO_BYTES, transcribe_audio

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/asr", tags=["asr"])


class ASRResponse(BaseModel):
    text: str


@router.post("/transcribe", response_model=ASRResponse)
async def transcribe(file: UploadFile = File(..., description="录音文件 webm/wav/mp3")):
    try:
        raw = await file.read()
        if not raw:
            raise HTTPException(status_code=400, detail="未收到音频数据")
        if len(raw) > MAX_AUDIO_BYTES:
            raise HTTPException(status_code=400, detail="音频文件过大，请缩短录音时长")

        filename = file.filename or "recording.webm"
        content_type = file.content_type or "audio/webm"
        text = await transcribe_audio(raw, filename=filename, content_type=content_type)
        return ASRResponse(text=text)
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        logger.exception("ASR transcribe failed")
        raise HTTPException(status_code=502, detail=f"语音识别失败: {e}") from e
