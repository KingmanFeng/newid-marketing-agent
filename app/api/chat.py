import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.config.models import resolve_model
from app.core.settings import get_settings
from app.models.schemas import ChatRequest, ChatResponse
from app.services.lead_extract import should_prompt_lead
from app.services.prompt import build_system_prompt
from app.services.siliconflow import (
    chat_completion,
    chat_completion_stream,
    format_sse,
)
from app.store.session_leads import capture_lead_from_message

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/chat", tags=["chat"])


def _try_capture_lead(req: ChatRequest):
    try:
        return capture_lead_from_message(
            req.message,
            req.session_id,
            req.gender,
            req.seat_position,
        )
    except Exception as e:
        logger.warning("Lead capture failed: %s", e)
        return None


def _http_error_from_exception(e: Exception) -> HTTPException:
    err = str(e)
    if "balance is insufficient" in err or "30001" in err:
        return HTTPException(status_code=402, detail="硅基流动账户余额不足，请充值后再试")
    if isinstance(e, ValueError):
        return HTTPException(status_code=503, detail=str(e))
    return HTTPException(status_code=502, detail=f"大模型调用失败: {err}")


def _build_suffix(
    reply: str,
    req: ChatRequest,
    extracted,
) -> tuple:
    lead_prompt = False
    suffix = ""
    if not extracted and should_prompt_lead(len(req.history) + 1, req.message):
        if "姓名" not in reply and "手机" not in reply:
            lead_prompt = True
            suffix = "\n\n方便留个姓名和手机号吗？我帮您登记，专属顾问会尽快联系您～"
    if extracted:
        suffix += (
            f"\n\n已为您登记：{extracted.name}"
            f"（{extracted.phone[:3]}****{extracted.phone[-4:]}），感谢信任！"
        )
    return suffix, lead_prompt


@router.post("", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    system_prompt = build_system_prompt(
        req.gender,
        req.seat_position,
        is_first_turn=len(req.history) == 0,
        user_message=req.message,
    )
    extracted = _try_capture_lead(req)
    model_id = resolve_model(req.model, get_settings().siliconflow_model)

    try:
        reply = await chat_completion(
            system_prompt, req.history, req.message, model=model_id
        )
    except Exception as e:
        logger.exception("Chat failed")
        raise _http_error_from_exception(e) from e

    suffix, lead_prompt = _build_suffix(reply, req, extracted)
    reply += suffix

    return ChatResponse(
        reply=reply,
        session_id=req.session_id,
        model=model_id,
        lead_prompt=lead_prompt,
        extracted_lead=extracted,
    )


@router.post("/stream")
async def chat_stream(req: ChatRequest):
    """SSE 流式对话：前端逐字展示模型输出。"""
    system_prompt = build_system_prompt(
        req.gender,
        req.seat_position,
        is_first_turn=len(req.history) == 0,
        user_message=req.message,
    )
    extracted = _try_capture_lead(req)
    model_id = resolve_model(req.model, get_settings().siliconflow_model)

    async def event_generator():
        full = ""
        try:
            if extracted:
                yield format_sse(
                    "meta",
                    {
                        "extracted_lead": extracted.model_dump(),
                        "model": model_id,
                    },
                )

            async for token in chat_completion_stream(
                system_prompt, req.history, req.message, model=model_id
            ):
                full += token
                yield format_sse("token", {"content": token})

            suffix, lead_prompt = _build_suffix(full, req, extracted)
            if suffix:
                full += suffix
                yield format_sse("token", {"content": suffix})

            yield format_sse(
                "done",
                {
                    "reply": full,
                    "session_id": req.session_id,
                    "model": model_id,
                    "lead_prompt": lead_prompt,
                    "extracted_lead": extracted.model_dump() if extracted else None,
                },
            )
        except Exception as e:
            logger.exception("Chat stream failed")
            err = _http_error_from_exception(e)
            yield format_sse("error", {"detail": err.detail})

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
