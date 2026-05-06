from typing import Literal

from app.services.memory_service import memory_service


class HistoryService:
    def load(self) -> list[dict[str, str]]:
        return memory_service.load_history()

    def add(self, role: Literal["user", "assistant"], message: str) -> dict[str, str]:
        return memory_service.add_message(role, message)

    def clear(self) -> None:
        memory_service.clear_history()


history_service = HistoryService()
