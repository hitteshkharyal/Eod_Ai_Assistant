"""Streamlit entry point for the Phase 1 online AI EOD Assistant MVP."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import date
from typing import Iterator

import streamlit as st

from ai_eod_assistant.ai.gemini import GeminiProvider
from ai_eod_assistant.config.settings import get_settings
from ai_eod_assistant.backend.eod_service import EODService
from ai_eod_assistant.database.db import get_connection


@contextmanager
def service_context() -> Iterator[EODService]:
    """Yield an initialized backend service and close its SQLite connection."""
    connection = get_connection()
    try:
        yield EODService(connection)
    finally:
        connection.close()


def render_dashboard() -> None:
    st.title("AI EOD Assistant")
    today = date.today()
    with service_context() as service:
        inputs = service.build_preview(today).inputs
        reports = service.recent_reports(5)
    st.metric("Today's text entries", len(inputs))
    st.subheader("Recent reports")
    for report in reports:
        st.write(f"{report.date.isoformat()} — {report.ai_provider}")


def render_add_activity() -> None:
    st.header("Add Text Activity")
    content = st.text_area("What did you work on today?", height=180)
    if st.button("Save activity", type="primary"):
        if not content.strip():
            st.warning("Please enter work details before saving.")
            return
        with service_context() as service:
            service.add_text_activity(content)
        st.success("Activity saved as confirmed user-provided evidence.")


def render_generate_eod() -> None:
    st.header("Generate EOD")
    report_date = st.date_input("Report date", value=date.today())
    settings = get_settings()
    api_key = st.session_state.get("gemini_api_key") or settings.gemini_api_key
    model = st.session_state.get("gemini_model") or settings.gemini_model
    with service_context() as service:
        preview = service.build_preview(report_date)
    evidence = preview.evidence
    with st.expander("Evidence that will be sent to Gemini", expanded=True):
        st.code(evidence or "No confirmed evidence for this date yet.")
    if st.button("Generate and save EOD", type="primary"):
        if not api_key:
            st.error("Add GEMINI_API_KEY in .env or the Settings page before generating an EOD.")
            return
        try:
            provider = GeminiProvider(api_key=api_key, model=model)
            with service_context() as service:
                saved_report = service.generate_and_save_eod(report_date, provider, f"gemini:{model}")
            st.success("EOD generated and saved.")
            st.markdown(saved_report.content)
        except Exception as exc:  # noqa: BLE001 - UI should show friendly provider failures.
            st.error(f"Could not generate EOD: {exc}")


def render_history() -> None:
    st.header("EOD History")
    with service_context() as service:
        reports = service.recent_reports(30)
    if not reports:
        st.info("No EOD reports saved yet.")
    for report in reports:
        with st.expander(f"{report.date.isoformat()} — {report.ai_provider}"):
            st.markdown(report.content)


def render_settings() -> None:
    st.header("Settings")
    settings = get_settings()
    st.caption("API keys are kept in memory for this Streamlit session or loaded from .env. They are not saved to SQLite.")
    api_key = st.text_input("Gemini API key", value=st.session_state.get("gemini_api_key", ""), type="password")
    model = st.text_input("Gemini model", value=st.session_state.get("gemini_model", settings.gemini_model))
    if st.button("Apply settings"):
        st.session_state["gemini_api_key"] = api_key.strip()
        st.session_state["gemini_model"] = model.strip() or settings.gemini_model
        with service_context() as service:
            service.save_model_setting(st.session_state["gemini_model"])
        st.success("Settings applied for this session.")


def main() -> None:
    st.set_page_config(page_title="AI EOD Assistant", page_icon="📝", layout="wide")
    page = st.sidebar.radio(
        "Navigation",
        ["Dashboard", "Add Activity", "Generate EOD", "EOD History", "Settings"],
    )
    if page == "Dashboard":
        render_dashboard()
    elif page == "Add Activity":
        render_add_activity()
    elif page == "Generate EOD":
        render_generate_eod()
    elif page == "EOD History":
        render_history()
    else:
        render_settings()


if __name__ == "__main__":
    main()
