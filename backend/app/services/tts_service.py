import base64
import re
from pathlib import Path
from uuid import uuid4

import httpx

from app.config import settings


SARVAM_TTS_URL = "https://api.sarvam.ai/text-to-speech"
AUDIO_DIR = Path(__file__).resolve().parents[2] / "static" / "audio"


def clean_text_for_tts(text: str) -> str:
    print(f"[TTS] text before clean: {text}", flush=True)
    cleaned = re.sub(r"https?://\S+|www\.\S+", " ", text)
    cleaned = re.sub(r"```.*?```", " ", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"`([^`]*)`", r"\1", cleaned)
    cleaned = re.sub(
        r"\{[^{}]*(?:action|audioUrl|replyText|intent|phoneNumber|provider|fallback)[^{}]*\}",
        " ",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(
        r"\b(?:action|audioUrl|replyText|intent|phoneNumber|provider|fallback)\s*[:=]\s*\S+",
        " ",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"[*#_`\[\]{}>]+", " ", cleaned)
    cleaned = re.sub(r"[\U0001F300-\U0001FAFF\U00002700-\U000027BF\U00002600-\U000026FF]", " ", cleaned)
    cleaned = re.sub(r"[:;|~^=<>]+", " ", cleaned)
    cleaned = re.sub(r"(?<!\d)[+\-](?!\d)", " ", cleaned)
    cleaned = re.sub(r"([!?.,]){2,}", r"\1", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    cleaned = cleaned[:350] or "Jay Jagannath. Mu tumara Odia Jarvis."
    print(f"[TTS] text after clean: {cleaned}", flush=True)
    return cleaned


class TTSService:
    async def synthesize(self, text: str, base_url: str | None = None) -> dict[str, str | bool | None]:
        print(f"[TTS] SARVAM_API_KEY exists: {bool(settings.SARVAM_API_KEY)}", flush=True)

        if not settings.SARVAM_API_KEY:
            print("[TTS] Falling back to browser", flush=True)
            return {"audioUrl": None, "provider": "browser", "fallback": True}

        speakable_text = clean_text_for_tts(text)
        base_payload = {
            "text": speakable_text,
            "speaker": "anushka",
            "model": "bulbul:v3",
            "pace": 1.0,
            "output_audio_codec": "mp3",
        }

        last_error = "unknown"
        speakers = [settings.sarvam_tts_speaker]
        if "shubh" not in speakers:
            speakers.append("shubh")

        for language_code in ["od-IN", "or-IN"]:
            for speaker in speakers:
                payload = {
                    **base_payload,
                    "target_language_code": language_code,
                    "speaker": speaker,
                }
                print(f"[TTS] calling Sarvam language={language_code} speaker={speaker}", flush=True)

                try:
                    async with httpx.AsyncClient(timeout=20.0) as client:
                        response = await client.post(
                            SARVAM_TTS_URL,
                            headers={
                                "api-subscription-key": settings.SARVAM_API_KEY,
                                "Content-Type": "application/json",
                            },
                            json=payload,
                        )
                        print(f"[TTS] Sarvam status code: {response.status_code}", flush=True)

                        if response.status_code >= 400:
                            last_error = response.text[:1000]
                            print(f"[TTS] Sarvam error: {last_error}", flush=True)
                            continue

                        data = response.json()
                        print(f"[TTS] Sarvam response keys: {list(data.keys())}", flush=True)
                except httpx.HTTPError as error:
                    last_error = str(error)
                    print(f"[TTS] Sarvam error: {last_error}", flush=True)
                    continue
                except ValueError as error:
                    last_error = f"invalid JSON response: {error}"
                    print(f"[TTS] Sarvam error: {last_error}", flush=True)
                    continue

                audio_chunks = self._extract_audio_chunks(data)
                if not audio_chunks:
                    last_error = "response did not include base64 audio"
                    print(f"[TTS] Sarvam error: {last_error}", flush=True)
                    continue

                audio_url = self._save_audio(audio_chunks, base_url)
                if audio_url:
                    print(f"[TTS] returning audioUrl: {audio_url}", flush=True)
                    return {"audioUrl": audio_url, "provider": "sarvam", "fallback": False}

        print(f"[TTS] Sarvam error: {last_error}", flush=True)
        print("[TTS] Falling back to browser", flush=True)
        return {"audioUrl": None, "provider": "browser", "fallback": True}

    def placeholder(self) -> dict:
        provider = "browser" if not settings.SARVAM_API_KEY else "sarvam"
        return {
            "provider": provider,
            "status": "browser_fallback" if provider == "browser" else "ready",
            "audioUrl": None,
            "fallback": provider == "browser",
            "message": "Browser speechSynthesis fallback is available.",
        }

    def _save_audio(self, audio_chunks: list[str], base_url: str | None) -> str | None:
        try:
            audio_bytes = b"".join(base64.b64decode(chunk) for chunk in audio_chunks)
            AUDIO_DIR.mkdir(parents=True, exist_ok=True)
            filename = f"odia-jarvis-{uuid4().hex}.mp3"
            file_path = AUDIO_DIR / filename
            file_path.write_bytes(audio_bytes)
        except (OSError, ValueError) as error:
            print(f"[TTS] Sarvam error: audio save failed: {error}", flush=True)
            return None

        public_base_url = (base_url or settings.backend_public_url).rstrip("/")
        audio_url = f"{public_base_url}/static/audio/{filename}"
        print(f"[TTS] saved audio file: {file_path}", flush=True)
        return audio_url

    @staticmethod
    def _extract_audio_chunks(data: dict) -> list[str]:
        audios = data.get("audios")
        if isinstance(audios, list) and audios:
            return [audio for audio in audios if isinstance(audio, str)]

        audio = data.get("audio")
        if isinstance(audio, str):
            return [audio]

        audio_content = data.get("audioContent")
        if isinstance(audio_content, str):
            return [audio_content]

        return []


tts_service = TTSService()
