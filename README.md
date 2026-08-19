# AI EOD Assistant

Phase 1 is an online MVP for preparing factual daily End-of-Day reports from explicit user-entered text.

## What is included in Phase 1

- Streamlit desktop-friendly web UI
- Backend service layer for the Phase 1 EOD workflow
- SQLite persistence with safe table creation
- User-entered text activity capture
- Gemini API provider behind an `AIProvider` abstraction
- Factual EOD prompt with evidence priority rules
- Save and view generated EOD history
- Session/.env-based settings without hardcoded secrets
- Basic backend and snapshot tests for core logic

## Privacy stance

The MVP does **not** implement keylogging, credential capture, covert monitoring, document scanning, chat scraping, STT/TTS, or automatic device activity capture. Only text that you explicitly enter is stored and sent to Gemini for Phase 1 EOD generation.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set:

```bash
GEMINI_API_KEY=your_key_here
```

The default model is `gemini-2.5-flash-lite`, which is intended to stay low-cost/free-tier friendly. You can change `GEMINI_MODEL` in `.env`.

## Run

```bash
streamlit run ai_eod_assistant/app.py
```

## Manual MVP workflow

1. Open **Add Activity**.
2. Enter confirmed work you performed today.
3. Open **Generate EOD**.
4. Review the evidence block that will be sent to Gemini.
5. Generate and save the report.
6. Open **EOD History** to review saved reports.

## Tests

```bash
pytest
```

Snapshot tests live in `ai_eod_assistant/tests/snapshots/` and verify the stable prompt/evidence/report contracts used by the backend service.

## Future milestones

- Phase 2: STT + voice input + TTS
- Phase 3: PDF/DOCX/XLSX/TXT processing
- Phase 4: Imported chat analysis
- Phase 5: Local device activity monitoring
- Phase 6: Activity grouping, project detection, confidence scoring
- Phase 7: Advanced EOD generation
- Phase 8: Offline local LLM
- Phase 9: Online/offline provider switch
- Phase 10: Windows packaging and optimization
