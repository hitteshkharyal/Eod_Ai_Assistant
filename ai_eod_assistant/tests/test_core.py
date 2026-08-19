from __future__ import annotations

from datetime import date

from ai_eod_assistant.ai.base import AIProvider
from ai_eod_assistant.ai.eod_generator import EODGenerator
from ai_eod_assistant.ai.prompts import build_eod_prompt
from ai_eod_assistant.database.db import get_engine, get_session_factory, initialize_database
from ai_eod_assistant.database.repositories import EODReportRepository, UserInputRepository
from ai_eod_assistant.processing.context import build_text_evidence


class FakeProvider(AIProvider):
    name = "fake"

    def generate(self, prompt: str) -> str:
        assert "Never invent work" in prompt
        return "## EOD — 2026-08-19\n\n### Work Completed\n- Wrote tests."


def test_prompt_contains_evidence_priority() -> None:
    prompt = build_eod_prompt(date(2026, 8, 19), "Implemented MVP")
    assert "Evidence priority" in prompt
    assert "Implemented MVP" in prompt


def test_eod_generator_uses_provider() -> None:
    report = EODGenerator(FakeProvider()).generate_report(date(2026, 8, 19), "Wrote tests")
    assert "Work Completed" in report


def test_database_repositories_round_trip() -> None:
    engine = get_engine("sqlite:///:memory:")
    initialize_database(engine)
    factory = get_session_factory(engine)
    with factory() as session:
        saved = UserInputRepository(session).add_text("Built Phase 1")
        assert saved.id is not None
        inputs = UserInputRepository(session).list_for_date(saved.timestamp.date())
        evidence = build_text_evidence(inputs)
        assert "Built Phase 1" in evidence
        report = EODReportRepository(session).save(saved.timestamp.date(), "Report", "fake")
        assert report.id is not None
        assert EODReportRepository(session).list_recent(1)[0].content == "Report"
