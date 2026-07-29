import json
import logging
from typing import AsyncIterator, List, Optional

from openai import AsyncOpenAI

from app.core.settings import get_settings
from app.models.schemas import ChatMessage

logger = logging.getLogger(__name__)

# 海外机房访问国内 API 需更长超时，避免流式回复被截断
_LLM_TIMEOUT_SEC = 180.0


def _openai_client(settings) -> AsyncOpenAI:
    return AsyncOpenAI(
        api_key=settings.siliconflow_api_key,
        base_url=settings.siliconflow_base_url,
        timeout=_LLM_TIMEOUT_SEC,
        max_retries=2,
    )


async def chat_completion(
    system_prompt: str,
    history: List[ChatMessage],
    user_message: str,
    model: Optional[str] = None,
) -> str:
    settings = get_settings()
    if not settings.siliconflow_api_key:
        raise ValueError(
            "未配置 SILICONFLOW_API_KEY，请在 marketing_agent/.env 中填写硅基流动 API Key"
        )

    from app.config.models import resolve_model

    model_id = resolve_model(model, settings.siliconflow_model)

    client = _openai_client(settings)

    messages = _build_messages(system_prompt, history, user_message)

    try:
        resp = await client.chat.completions.create(
            model=model_id,
            messages=messages,
            temperature=settings.siliconflow_temperature,
            max_tokens=settings.siliconflow_max_tokens,
        )
        content = resp.choices[0].message.content
        if not content or not content.strip():
            raise ValueError("模型返回空内容")
        return content.strip()
    except Exception as e:
        logger.exception("SiliconFlow API error: %s", e)
        raise


def _build_messages(
    system_prompt: str,
    history: List[ChatMessage],
    user_message: str,
) -> List[dict]:
    messages = [{"role": "system", "content": system_prompt}]
    for msg in history[-12:]:
        messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": user_message})
    return messages


async def chat_completion_stream(
    system_prompt: str,
    history: List[ChatMessage],
    user_message: str,
    model: Optional[str] = None,
) -> AsyncIterator[str]:
    """流式返回模型生成的文本片段。"""
    settings = get_settings()
    if not settings.siliconflow_api_key:
        raise ValueError(
            "未配置 SILICONFLOW_API_KEY，请在 marketing_agent/.env 中填写硅基流动 API Key"
        )

    from app.config.models import resolve_model

    model_id = resolve_model(model, settings.siliconflow_model)
    client = _openai_client(settings)
    messages = _build_messages(system_prompt, history, user_message)

    try:
        stream = await client.chat.completions.create(
            model=model_id,
            messages=messages,
            temperature=settings.siliconflow_temperature,
            max_tokens=settings.siliconflow_max_tokens,
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta.content if chunk.choices else None
            if delta:
                yield delta
    except Exception as e:
        logger.exception("SiliconFlow stream error: %s", e)
        raise


def format_sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"
