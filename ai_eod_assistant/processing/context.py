"""Context building from persisted evidence."""
from __future__ import annotations

from ai_eod_assistant.database.models import UserInput


def build_text_evidence(user_inputs: list[UserInput]) -> str:
    """Convert user text inputs into a clear evidence block for the model."""
    if not user_inputs:
        return ""
    lines = ["Confirmed user-provided text evidence:"]
    for item in user_inputs:
        lines.append(f"- [{item.timestamp.isoformat()}] {item.content}")
    return "\n".join(lines)
