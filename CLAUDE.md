# CLAUDE.md — FDE Interview Prep Assistant

> Claude Code reads this file at the start of every session. It's how you onboard
> the agent to THIS project — the way a senior engineer briefs a new hire.
>
> 🚧 This is a **skeleton on purpose**. You complete the TODO sections in
> **Module 1**, after touring the codebase with Claude Code.

## What we're building
A small FastAPI app that runs mock Forward Deployed Engineer interviews and
scores the answers against a rubric. Favour **clarity over cleverness** — every
line should be explainable in an interview.

## Stack
- Python 3.11+, **FastAPI** (served by uvicorn), **Pydantic v2**
- Data: plain **JSON files** in `data/` — no database
- Scoring: an offline **mock** scorer, or the **OpenAI API** when a key is set
  (the model id lives in one constant, `app/config.MODEL_ID`)
- Tests: **pytest** — never call the network in a test

## Project layout
- `app/main.py` — FastAPI app and route definitions only; no scoring or file I/O logic here
- `app/models.py` — every request/response Pydantic schema
- `app/data.py` — the *only* file that touches disk (questions, rubric, results)
- `app/scoring.py` — all scoring logic; `score_answer()` is the single entry point
- `app/config.py` — the one place for paths, `MODEL_ID`, and the `USE_MOCK` flag
- `data/` — `questions.json` (question bank), `rubric.md` (scoring rubric), `results.json` (append-only log of scored answers)
- `resources/` — reference guides for the interview rounds (not read by the app at runtime)
- `tests/` — pytest suite; must pass with no `OPENAI_API_KEY` set

## Conventions
- Disk access only through `app/data.py` — never `open()`/`json.load` elsewhere
- All request/response shapes are Pydantic models in `app/models.py`, not raw dicts
- Config values (paths, model id, feature flags) live in `app/config.py`, not scattered `os.environ.get()` calls
- The four rubric categories are the single list `scoring.RUBRIC_CATEGORIES` — keep it, `data/rubric.md`, and any OpenAI prompt in sync
- Route handlers in `main.py` stay thin: validate → call into `data`/`scoring` → return

## Guardrails for you, the agent
- **Never call the real OpenAI API from a test.** Tests must run with `USE_MOCK` true (no `OPENAI_API_KEY` in the test environment) — if you need to test `score_with_openai()`, mock the client, don't hit the network.
- **Don't fix the seeded bug or refactor `scoring.py` out of order.** This repo is a workshop in build → test → debug → refactor: write a failing test that exposes `compute_total()`'s bug *before* fixing it, and only refactor `format_scorecard()` once tests are green.
- **Don't change dependency versions without checking in first** — `requirements.txt` has at least one deliberate pin (`opentelemetry-api<1.46`, to work around a fastapi/opentelemetry incompatibility); don't "clean it up" without flagging it.
- **Don't let tests mutate `data/results.json` permanently** — if a test exercises `save_result()`, point it at a temp path/monkeypatched `DATA_DIR` rather than writing into the real data file.
- **No new persistence layer.** Storage stays as plain JSON files in `data/` — don't introduce a database or ORM.
- **Ask before adding a new third-party dependency** beyond what's already in `requirements.txt`.

## How to run
```
python -m venv .venv
.venv\Scripts\activate            # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
uvicorn app.main:app --reload     # open http://127.0.0.1:8000/docs
pytest -q
```
