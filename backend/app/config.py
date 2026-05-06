from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()


class Settings(BaseSettings):
    app_name: str = "Odia Jarvis API"
    environment: str = "development"
    frontend_url: str = "http://localhost:5173"

    GROQ_API_KEY: str | None = None
    GROQ_MODEL: str = "openai/gpt-oss-20b"
    SARVAM_API_KEY: str | None = None
    USE_MOCK_TTS: bool = True
    USE_MOCK_STT: bool = True
    llm_timeout_seconds: float = 12.0
    llm_max_tokens: int = 180

    backend_public_url: str = "http://127.0.0.1:8001"
    sarvam_tts_model: str = "bulbul:v3"
    sarvam_tts_language: str = "od-IN"
    sarvam_tts_speaker: str = "anushka"
    sarvam_tts_pace: float = 1.0
    sarvam_tts_sample_rate: int = 24000

    memory_file: str = "odia_jarvis_memory.json"
    history_file: str = "odia_jarvis_history.json"
    sqlite_db_file: str = "odia_jarvis.sqlite3"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
