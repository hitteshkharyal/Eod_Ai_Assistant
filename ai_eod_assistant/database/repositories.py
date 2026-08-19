"""Repository helpers for persistence operations."""
from __future__ import annotations

import sqlite3
from datetime import date, datetime

from ai_eod_assistant.database.models import AppSetting, EODReport, UserInput, utc_now


def _parse_datetime(value: str) -> datetime:
    return datetime.fromisoformat(value)


def _user_input_from_row(row: sqlite3.Row) -> UserInput:
    return UserInput(
        id=int(row["id"]),
        timestamp=_parse_datetime(row["timestamp"]),
        input_type=str(row["input_type"]),
        content=str(row["content"]),
    )


def _report_from_row(row: sqlite3.Row) -> EODReport:
    return EODReport(
        id=int(row["id"]),
        date=date.fromisoformat(str(row["date"])),
        content=str(row["content"]),
        created_at=_parse_datetime(str(row["created_at"])),
        ai_provider=str(row["ai_provider"]),
    )


class UserInputRepository:
    """Persistence operations for explicit user inputs."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection

    def add_text(self, content: str) -> UserInput:
        cleaned_content = content.strip()
        if not cleaned_content:
            raise ValueError("User input content cannot be empty.")
        timestamp = utc_now().isoformat()
        cursor = self.connection.execute(
            "INSERT INTO user_inputs (timestamp, input_type, content) VALUES (?, ?, ?)",
            (timestamp, "text", cleaned_content),
        )
        self.connection.commit()
        row = self.connection.execute("SELECT * FROM user_inputs WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return _user_input_from_row(row)

    def list_for_date(self, target_date: date) -> list[UserInput]:
        rows = self.connection.execute(
            "SELECT * FROM user_inputs WHERE substr(timestamp, 1, 10) = ? ORDER BY timestamp ASC",
            (target_date.isoformat(),),
        ).fetchall()
        return [_user_input_from_row(row) for row in rows]


class EODReportRepository:
    """Persistence operations for generated EOD reports."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection

    def save(self, report_date: date, content: str, ai_provider: str) -> EODReport:
        created_at = utc_now().isoformat()
        cursor = self.connection.execute(
            "INSERT INTO eod_reports (date, content, created_at, ai_provider) VALUES (?, ?, ?, ?)",
            (report_date.isoformat(), content, created_at, ai_provider),
        )
        self.connection.commit()
        row = self.connection.execute("SELECT * FROM eod_reports WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return _report_from_row(row)

    def list_recent(self, limit: int = 20) -> list[EODReport]:
        rows = self.connection.execute(
            "SELECT * FROM eod_reports ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [_report_from_row(row) for row in rows]


class SettingsRepository:
    """Persistence operations for non-secret settings."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection

    def set(self, key: str, value: str) -> None:
        self.connection.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        self.connection.commit()

    def get(self, key: str) -> str | None:
        row = self.connection.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return str(row["value"]) if row else None

    def list_all(self) -> list[AppSetting]:
        rows = self.connection.execute("SELECT key, value FROM settings ORDER BY key ASC").fetchall()
        return [AppSetting(key=str(row["key"]), value=str(row["value"])) for row in rows]
