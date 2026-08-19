"""Backend service layer for the Phase 1 EOD workflow."""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import date

from ai_eod_assistant.ai.base import AIProvider
from ai_eod_assistant.ai.eod_generator import EODGenerator
from ai_eod_assistant.database.db import initialize_database
from ai_eod_assistant.database.models import EODReport, UserInput
from ai_eod_assistant.database.repositories import EODReportRepository, SettingsRepository, UserInputRepository
from ai_eod_assistant.processing.context import build_text_evidence


@dataclass(frozen=True)
class EODPreview:
    """Prepared report evidence that can be reviewed before model generation."""

    report_date: date
    evidence: str
    inputs: list[UserInput]


class EODService:
    """Coordinates repositories, context building, AI generation, and report persistence."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection
        initialize_database(connection)
        self.user_inputs = UserInputRepository(connection)
        self.reports = EODReportRepository(connection)
        self.settings = SettingsRepository(connection)

    def add_text_activity(self, content: str) -> UserInput:
        """Store explicit user-provided text evidence."""
        return self.user_inputs.add_text(content)

    def build_preview(self, report_date: date) -> EODPreview:
        """Build the exact evidence block that may be sent to an AI provider."""
        inputs = self.user_inputs.list_for_date(report_date)
        return EODPreview(report_date=report_date, evidence=build_text_evidence(inputs), inputs=inputs)

    def generate_and_save_eod(self, report_date: date, provider: AIProvider, provider_label: str | None = None) -> EODReport:
        """Generate a report using reviewed evidence and save the result."""
        preview = self.build_preview(report_date)
        content = EODGenerator(provider).generate_report(report_date, preview.evidence)
        return self.reports.save(report_date, content, provider_label or provider.name)

    def recent_reports(self, limit: int = 20) -> list[EODReport]:
        """Return recently generated EOD reports."""
        return self.reports.list_recent(limit)

    def save_model_setting(self, model: str) -> None:
        """Persist the non-secret preferred model name."""
        self.settings.set("gemini_model", model)
