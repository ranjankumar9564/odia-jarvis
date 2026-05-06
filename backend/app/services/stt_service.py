from app.config import settings


class STTService:
    def placeholder(self) -> dict:
        status = "mock_stt" if settings.USE_MOCK_STT or not settings.SARVAM_API_KEY else "sarvam_placeholder"

        return {
            "provider": "Sarvam STT",
            "status": status,
            "message": "Browser speech recognition is primary. Backend Sarvam STT placeholder is not active.",
        }


stt_service = STTService()
