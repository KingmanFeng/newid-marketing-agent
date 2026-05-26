import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.config.models import resolve_model
from app.core.settings import get_settings
from app.models.schemas import ChatRequest, ChatResponse
from app.services.lead_extract import PENDING_NAME, should_prompt_lead
from app.services.memory import (
    format_memory_block,
    load_session_memory,
    update_session_memory,
)
from app.services.prompt import build_system_prompt
from app.services.reply_polish import polish_reply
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
            suffix = "\n\n要是方便，留个姓名和手机号，我让顾问跟您对接。"
    if extracted:
        mask = f"{extracted.phone[:3]}****{extracted.phone[-4:]}"
        suffix += (
            f"\n\n好的，{extracted.name}，手机号 {mask} 我记下了，顾问会联系您。"
        )
    return suffix, lead_prompt


def _build_system_prompt(req: ChatRequest) -> str:
    memory = load_session_memory(
        req.session_id,
        gender=req.gender,
        seat_position=req.seat_position,
    )
    return build_system_prompt(
        req.gender,
        req.seat_position,
        is_first_turn=len(req.history) == 0,
        user_message=req.message,
        memory_block=format_memory_block(memory),
    )


def _finalize_reply(
    reply: str,
    req: ChatRequest,
    extracted,
) -> tuple[str, bool, object, str]:
    body = polish_reply(reply)
    memory = load_session_memory(
        req.session_id,
        gender=req.gender,
        seat_position=req.seat_position,
    )
    if extracted and extracted.name and extracted.name != PENDING_NAME:
        memory.user_name = extracted.name
    update_session_memory(
        memory,
        user_message=req.message,
        assistant_reply=body,
        gender=req.gender,
        seat_position=req.seat_position,
    )
    suffix, lead_prompt = _build_suffix(body, req, extracted)
    return body + suffix, lead_prompt, extracted, suffix


@router.post("", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    system_prompt = _build_system_prompt(req)
    extracted = _try_capture_lead(req)
    model_id = resolve_model(req.model, get_settings().siliconflow_model)

    try:
        reply = await chat_completion(
            system_prompt, req.history, req.message, model=model_id
        )
    except Exception as e:
        logger.exception("Chat failed")
        raise _http_error_from_exception(e) from e

    reply, lead_prompt, extracted, _ = _finalize_reply(reply, req, extracted)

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
    system_prompt = _build_system_prompt(req)
    lead_extracted = _try_capture_lead(req)
    model_id = resolve_model(req.model, get_settings().siliconflow_model)

    async def event_generator():
        full = ""
        try:
            if lead_extracted:
                yield format_sse(
                    "meta",
                    {
                        "extracted_lead": lead_extracted.model_dump(),
                        "model": model_id,
                    },
                )

            async for token in chat_completion_stream(
                system_prompt, req.history, req.message, model=model_id
            ):
                full += token
                yield format_sse("token", {"content": token})

            final, lead_prompt, final_lead, suffix = _finalize_reply(
                full, req, lead_extracted
            )
            if suffix:
                yield format_sse("token", {"content": suffix})

            yield format_sse(
                "done",
                {
                    "reply": final,
                    "session_id": req.session_id,
                    "model": model_id,
                    "lead_prompt": lead_prompt,
                    "extracted_lead": (
                        final_lead.model_dump() if final_lead else None
                    ),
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
