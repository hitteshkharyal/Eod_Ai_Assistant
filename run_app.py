"""Cross-platform launcher for the Streamlit AI EOD Assistant app."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

APP_PATH = Path(__file__).resolve().parent / "ai_eod_assistant" / "app.py"


def main() -> int:
    """Run Streamlit through the current Python interpreter.

    Using ``python -m streamlit`` avoids Windows PATH issues where the
    ``streamlit.exe`` script is installed but its Scripts directory is not on PATH.
    """
    try:
        import streamlit  # noqa: F401
    except ModuleNotFoundError:
        print(
            "Streamlit is not installed for this Python environment.\n"
            "Run: python -m pip install -r requirements.txt\n"
            "Then run: python run_app.py",
            file=sys.stderr,
        )
        return 1

    command = [sys.executable, "-m", "streamlit", "run", str(APP_PATH)]
    return subprocess.call(command)


if __name__ == "__main__":
    raise SystemExit(main())
