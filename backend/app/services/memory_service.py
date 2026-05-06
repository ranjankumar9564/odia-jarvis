import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from app.config import settings


NAME_PATTERNS = [
    re.compile(r"\bmy name is\s+([A-Za-z][A-Za-z\s]{1,40})", re.IGNORECASE),
    re.compile(r"\bmora naam\s+([A-Za-z][A-Za-z\s]{1,40})", re.IGNORECASE),
    re.compile(r"\bmo(?:ra)? nama\s+([A-Za-z][A-Za-z\s]{1,40})", re.IGNORECASE),
]
LIKE_PATTERN = re.compile(r"\bi like\s+([A-Za-z][A-Za-z\s]{1,50})", re.IGNORECASE)
ODISHA_PATTERN = re.compile(r"\b(?:mu|mun|i am)\s+(.+?)\s+(?:ru|from)\b", re.IGNORECASE)


class MemoryService:
    def __init__(self) -> None:
        self.path = Path(settings.sqlite_db_file)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _init_db(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                    message TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT NOT NULL,
                    value TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    UNIQUE(key, value)
                )
                """
            )

    def add_message(self, role: Literal["user", "assistant"], message: str) -> dict[str, str]:
        timestamp = self._timestamp()
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO messages (role, message, timestamp) VALUES (?, ?, ?)",
                (role, message, timestamp),
            )

        return {"role": role, "message": message, "timestamp": timestamp}

    def load_history(self) -> list[dict[str, str]]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT role, message, timestamp FROM messages ORDER BY id ASC"
            ).fetchall()

        return [dict(row) for row in rows]

    def clear_history(self) -> None:
        with self._connect() as connection:
            connection.execute("DELETE FROM messages")

    def remember_from_text(self, text: str) -> list[str]:
        updates: list[str] = []

        for pattern in NAME_PATTERNS:
            name_match = pattern.search(text)
            if name_match:
                name = self._clean_value(name_match.group(1)).title()
                self._upsert_memory("name", name)
                updates.append(f"name: {name}")
                break

        like_match = LIKE_PATTERN.search(text)
        if like_match:
            preference = self._clean_value(like_match.group(1)).lower()
            self._upsert_memory("preference", preference)
            updates.append(f"likes {preference}")

        odisha_match = ODISHA_PATTERN.search(text)
        if odisha_match:
            place = self._clean_value(odisha_match.group(1)).title()
            if "odisha" in place.lower():
                self._upsert_memory("location", "Odisha")
                updates.append("location: Odisha")

        return updates

    def context_lines(self) -> list[str]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT key, value FROM memories ORDER BY id ASC LIMIT 20"
            ).fetchall()

        lines: list[str] = []
        for row in rows:
            key = row["key"]
            value = row["value"]
            if key == "name":
                lines.append(f"User name is {value}")
            elif key == "location":
                lines.append(f"User is from {value}")
            elif key == "preference":
                lines.append(f"User likes {value}")

        return lines

    def _upsert_memory(self, key: str, value: str) -> None:
        if not value:
            return

        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO memories (key, value, timestamp)
                VALUES (?, ?, ?)
                ON CONFLICT(key, value) DO UPDATE SET timestamp=excluded.timestamp
                """,
                (key, value, self._timestamp()),
            )

    @staticmethod
    def _timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _clean_value(value: str) -> str:
        return re.sub(r"[^A-Za-z\s]", "", value).strip()


memory_service = MemoryService()
