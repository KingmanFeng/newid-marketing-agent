import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.api.asr import router as asr_router
from app.api.chat import router as chat_router
from app.api.leads import router as leads_router
from app.api.models import router as models_router
from app.api.tts import router as tts_router
from app.core.settings import get_settings

settings = get_settings()
WEB_DIR = Path(__file__).parent.parent / "web"

app = FastAPI(
    title=settings.app_name,
    description="一汽大众 NEWID 智能座舱营销对话 Agent",
    version=settings.app_version,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(leads_router)
app.include_router(models_router)
app.include_router(tts_router)
app.include_router(asr_router)

if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")


@app.get("/")
async def index():
    h5_path = WEB_DIR / "h5.html"
    if h5_path.exists():
        return FileResponse(h5_path)
    index_path = WEB_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return HTMLResponse("<h1>web/h5.html 未找到</h1>")


@app.get("/h5")
async def h5_page():
    h5_path = WEB_DIR / "h5.html"
    if h5_path.exists():
        return FileResponse(h5_path)
    return HTMLResponse("<h1>web/h5.html 未找到</h1>")


@app.get("/classic")
async def classic_page():
    index_path = WEB_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return HTMLResponse("<h1>web/index.html 未找到</h1>")


@app.get("/healthz")
async def healthz():
    from pathlib import Path

    from app.config.models import get_model_ids
    from app.services.knowledge import load_knowledge_text

    key = settings.siliconflow_api_key or ""
    has_key = bool(key) and key != "your_siliconflow_api_key"
    kb = load_knowledge_text()
    data_dir = Path(settings.knowledge_path).parent
    memory_path = Path(settings.memory_path)

    return {
        "status": "ok",
        "default_model": settings.siliconflow_model,
        "temperature": settings.siliconflow_temperature,
        "max_tokens": settings.siliconflow_max_tokens,
        "available_models": len(get_model_ids()),
        "api_configured": has_key,
        "knowledge_loaded": len(kb) > 500,
        "knowledge_chars": len(kb),
        "data_dir_writable": data_dir.exists() and os.access(data_dir, os.W_OK),
        "memory_path": str(memory_path),
    }
