from __future__ import annotations

import sqlite3
from datetime import date

from ai_eod_assistant.ai.base import AIProvider
from ai_eod_assistant.ai.eod_generator import EODGenerator
from ai_eod_assistant.ai.prompts import build_eod_prompt
from ai_eod_assistant.backend.eod_service import EODService
from ai_eod_assistant.database.db import initialize_database
from ai_eod_assistant.processing.context import build_text_evidence


class FakeProvider(AIProvider):
    name = "fake"

    def generate(self, prompt: str) -> str:
        assert "Never invent work" in prompt
        return "## EOD — 2026-08-19\n\n### Work Completed\n- Wrote tests."


def memory_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    initialize_database(connection)
    return connection


def test_prompt_contains_evidence_priority() -> None:
    prompt = build_eod_prompt(date(2026, 8, 19), "Implemented MVP")
    assert "Evidence priority" in prompt
    assert "Implemented MVP" in prompt


def test_eod_generator_uses_provider() -> None:
    report = EODGenerator(FakeProvider()).generate_report(date(2026, 8, 19), "Wrote tests")
    assert "Work Completed" in report


def test_backend_service_round_trip() -> None:
    with memory_connection() as connection:
        service = EODService(connection)
        saved = service.add_text_activity("Built Phase 1 backend service")
        assert saved.id is not None
        preview = service.build_preview(saved.timestamp.date())
        assert "Built Phase 1 backend service" in preview.evidence
        report = service.generate_and_save_eod(saved.timestamp.date(), FakeProvider())
        assert report.id is not None
        assert service.recent_reports(1)[0].content.startswith("## EOD")


def test_context_builder_empty_evidence() -> None:
    assert build_text_evidence([]) == ""
