"""Repository helpers for persistence operations."""
from __future__ import annotations

from datetime import date

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from ai_eod_assistant.database.models import AppSetting, EODReport, UserInput


class UserInputRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add_text(self, content: str) -> UserInput:
        item = UserInput(input_type="text", content=content.strip())
        self.session.add(item)
        self.session.commit()
        self.session.refresh(item)
        return item

    def list_for_date(self, target_date: date) -> list[UserInput]:
        rows = self.session.scalars(select(UserInput).order_by(UserInput.timestamp.asc())).all()
        return [row for row in rows if row.timestamp.date() == target_date]


class EODReportRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def save(self, report_date: date, content: str, ai_provider: str) -> EODReport:
        report = EODReport(date=report_date, content=content, ai_provider=ai_provider)
        self.session.add(report)
        self.session.commit()
        self.session.refresh(report)
        return report

    def list_recent(self, limit: int = 20) -> list[EODReport]:
        return list(self.session.scalars(select(EODReport).order_by(desc(EODReport.created_at)).limit(limit)).all())


class SettingsRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def set(self, key: str, value: str) -> None:
        setting = self.session.get(AppSetting, key) or AppSetting(key=key, value=value)
        setting.value = value
        self.session.merge(setting)
        self.session.commit()

    def get(self, key: str) -> str | None:
        setting = self.session.get(AppSetting, key)
        return setting.value if setting else None
