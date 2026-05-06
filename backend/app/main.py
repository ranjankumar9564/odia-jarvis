from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.routes.chat import router as chat_router


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="FastAPI backend for the Odia Jarvis AI voice assistant.",
)

STATIC_DIR = Path(__file__).resolve().parents[1] / "static"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.include_router(chat_router)
