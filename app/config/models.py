"""硅基流动模型广场常用模型（可在网页下拉切换）。"""

from typing import List, Optional

from pydantic import BaseModel


class ModelOption(BaseModel):
    id: str
    name: str
    tag: str = ""
    description: str = ""


# 默认推荐列表（按营销对话场景筛选：中文好、响应快、成本适中）
AVAILABLE_MODELS: List[ModelOption] = [
    ModelOption(
        id="deepseek-ai/DeepSeek-V3",
        name="DeepSeek V3",
        tag="推荐",
        description="综合能力强，适合专业座舱介绍（默认）",
    ),
    ModelOption(
        id="deepseek-ai/DeepSeek-V2.5",
        name="DeepSeek V2.5",
        tag="快速",
        description="响应更快，适合简短互动",
    ),
    ModelOption(
        id="Qwen/Qwen2.5-72B-Instruct",
        name="Qwen2.5 72B",
        tag="旗舰",
        description="理解力强，适合复杂对比问答",
    ),
    ModelOption(
        id="Qwen/Qwen2.5-32B-Instruct",
        name="Qwen2.5 32B",
        tag="均衡",
        description="性能与速度平衡",
    ),
    ModelOption(
        id="Qwen/Qwen2.5-7B-Instruct",
        name="Qwen2.5 7B",
        tag="极速",
        description="轻量快速，适合演示与高并发",
    ),
    ModelOption(
        id="THUDM/glm-4-9b-chat",
        name="GLM-4 9B",
        tag="轻量",
        description="体积小、延迟低",
    ),
    ModelOption(
        id="meta-llama/Meta-Llama-3.1-70B-Instruct",
        name="Llama 3.1 70B",
        tag="通用",
        description="通用大模型，英文表现突出",
    ),
    ModelOption(
        id="deepseek-ai/DeepSeek-R1",
        name="DeepSeek R1",
        tag="推理",
        description="深度推理，回复更慢但逻辑更细",
    ),
]

_DEFAULT_IDS = {m.id for m in AVAILABLE_MODELS}


def get_model_ids() -> List[str]:
    return [m.id for m in AVAILABLE_MODELS]


def resolve_model(requested: Optional[str], fallback: str) -> str:
    """校验请求的 model id，非法则回退默认。"""
    if requested and requested in _DEFAULT_IDS:
        return requested
    if fallback in _DEFAULT_IDS:
        return fallback
    return AVAILABLE_MODELS[0].id


def get_model_option(model_id: str) -> Optional[ModelOption]:
    for m in AVAILABLE_MODELS:
        if m.id == model_id:
            return m
    return None
