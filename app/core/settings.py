from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "NEWID 智能座舱营销顾问"
    app_version: str = "1.0.0"
    host: str = "0.0.0.0"
    port: int = 8080

    siliconflow_api_key: str = ""
    siliconflow_base_url: str = "https://api.siliconflow.cn/v1"
    siliconflow_model: str = "deepseek-ai/DeepSeek-V3"
    siliconflow_temperature: float = 0.75
    siliconflow_max_tokens: int = 2048
    siliconflow_asr_model: str = "FunAudioLLM/SenseVoiceSmall"

    knowledge_path: str = str(ROOT_DIR / "data" / "knowledge.md")
    leads_path: str = str(ROOT_DIR / "data" / "leads.json")
    memory_path: str = str(ROOT_DIR / "data" / "session_memories.json")


@lru_cache
def get_settings() -> Settings:
    return Settings()
