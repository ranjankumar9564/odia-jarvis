from typing import Any

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

from app.services.history_service import history_service
from app.services.intent_router import intent_router
from app.services.llm_service import llm_service
from app.services.memory_service import memory_service
from app.services.stt_service import stt_service
from app.services.tts_service import tts_service

router = APIRouter(prefix="/api", tags=["assistant"])


class ChatRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)
    language: str = "or-IN"


class VoicePlaceholderRequest(BaseModel):
    text: str | None = None
    audioBase64: str | None = None
    language: str = "or-IN"


class AssistantResponse(BaseModel):
    replyText: str
    intent: str
    action: dict[str, Any] | None = None
    memoryUsed: list[str] = Field(default_factory=list)
    audioUrl: str | None = None


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)


class TTSResponse(BaseModel):
    audioUrl: str | None = None
    provider: str
    fallback: bool = False


class HistoryMessage(BaseModel):
    role: str
    message: str
    timestamp: str


@router.get("/history", response_model=list[HistoryMessage])
def history() -> list[dict[str, str]]:
    return history_service.load()


@router.delete("/history")
def clear_history() -> dict[str, str]:
    history_service.clear()
    return {"status": "cleared"}


@router.post("/chat", response_model=AssistantResponse)
async def chat(payload: ChatRequest) -> AssistantResponse:
    history_service.add("user", payload.text)
    intent, action = intent_router.detect(payload.text)
    memory_updates = memory_service.remember_from_text(payload.text)
    memory_context = memory_service.context_lines()

    if intent == "phone_call" and action:
        reply_text = "Mu number detect karichi. Call karibi?"
        history_service.add("assistant", reply_text)
        return AssistantResponse(
            replyText=reply_text,
            intent=intent,
            action=action,
            memoryUsed=memory_context,
            audioUrl=None,
        )

    llm_reply = await llm_service.generate(payload.text, intent, memory_context)
    reply_text = llm_reply or fallback_reply(payload.text, intent, memory_updates, memory_context)
    history_service.add("assistant", reply_text)

    return AssistantResponse(
        replyText=reply_text,
        intent=intent,
        action=action,
        memoryUsed=memory_context,
        audioUrl=None,
    )


@router.post("/stt", response_model=AssistantResponse)
def speech_to_text(_: VoicePlaceholderRequest) -> AssistantResponse:
    details = stt_service.placeholder()
    return AssistantResponse(
        replyText=f"{details['message']} Status: {details['status']}.",
        intent="stt_placeholder",
        action=None,
        memoryUsed=[],
        audioUrl=None,
    )


@router.post("/tts", response_model=TTSResponse)
async def text_to_speech(payload: TTSRequest, request: Request) -> TTSResponse:
    result = await tts_service.synthesize(payload.text, str(request.base_url))
    return TTSResponse(**result)


@router.get("/tts/test", response_model=TTSResponse)
async def test_text_to_speech(request: Request) -> TTSResponse:
    result = await tts_service.synthesize(
        "Jay Jagannath. Mu tumara Odia Jarvis. Kemiti achha?",
        str(request.base_url),
    )
    return TTSResponse(**result)


def fallback_reply(text: str, intent: str, memory_updates: list[str], memory_context: list[str]) -> str:
    name_hint = next((line.replace("User name is ", "") for line in memory_context if line.startswith("User name is ")), "")
    name_prefix = f"{name_hint}, " if name_hint else ""

    if memory_updates:
        return f"Thik achhi, mu mane rakhibi: {', '.join(memory_updates)}."

    if intent == "greeting_jagannath":
        return f"{name_prefix}Jay Jagannath! Odisha ra energy alaga level. Mu achhi, kahantu kana kariba?"

    if intent == "gk":
        return "GK mode on. Question clear kari pachara, mu short answer debi."

    if intent == "relationship_advice":
        return "GF advice: honest ruh, respect dia, pressure kara nahi. Real care sabuthu attractive."

    if intent == "odia_recipe":
        return "Odia recipe pain dish name kaha. Mu ingredients plus simple steps debi."

    if intent == "motivation":
        return f"{name_prefix}haar maniba option nuhe. Aji chhota step nia, kaliku confidence double haba."

    return f"{name_prefix}Mu sunili: {text}. Short re kahile, mu help karibaku ready."
