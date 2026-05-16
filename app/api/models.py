from typing import List

from fastapi import APIRouter

from app.config.models import AVAILABLE_MODELS, ModelOption
from app.core.settings import get_settings

router = APIRouter(prefix="/api/v1/models", tags=["models"])


@router.get("", response_model=List[ModelOption])
def list_models() -> List[ModelOption]:
    settings = get_settings()
    default_id = settings.siliconflow_model
    return [
        ModelOption(
            id=m.id,
            name=m.name,
            tag=("默认" if m.id == default_id else m.tag),
            description=m.description,
        )
        for m in AVAILABLE_MODELS
    ]
