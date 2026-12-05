# FDE Interview Prep Assistant

A small FastAPI app that runs mock Forward Deployed Engineer (FDE) interviews
and scores the answers against a rubric.

## Stack

- Python 3.11+, **FastAPI** (served by uvicorn), **Pydantic v2**
- Data: plain **JSON files** in `data/` — no database
- Scoring: an offline **mock** scorer, or the **OpenAI API** when a key is
  set (model id lives in `app/config.MODEL_ID`)
- Tests: **pytest** — never calls the network

## How to run

```
python -m venv .venv
.venv\Scripts\activate            # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
uvicorn app.main:app --reload     # open http://127.0.0.1:8000/docs
pytest -q
```

## Endpoints

| Method | Path | What it does |
|---|---|---|
| `GET` | `/health` | Liveness check |
| `GET` | `/rounds` | List available interview round types |
| `GET` | `/questions?round=` | Questions for one round |
| `GET` | `/progress` | Aggregate practice stats: rounds practised, average score (see [specs/001-progress-endpoint/spec.md](specs/001-progress-endpoint/spec.md)) |
| `POST` | `/score` | Score an answer against the rubric and save the result |

## Project layout

- `app/main.py` — FastAPI app and route definitions only
- `app/models.py` — every request/response Pydantic schema
- `app/data.py` — the only file that touches disk (questions, rubric, results)
- `app/scoring.py` — all scoring logic; `score_answer()` is the entry point
- `app/config.py` — paths, `MODEL_ID`, and the `USE_MOCK` flag
- `data/` — `questions.json`, `rubric.md`, `results.json` (append-only log)
- `resources/` — reference guides for each interview round (decomposition,
  behavioral, system design, negotiation)
- `tests/` — pytest suite; passes with no `OPENAI_API_KEY` set
- `specs/` — spec + task breakdowns for individual features
- `plans/` — plan-mode output saved for reference

## Tooling

- **`.claude/hooks/`** — a `PreToolUse` hook blocks reading `.env`; a
  `PostToolUse` hook runs `ruff` and `mypy` after edits
- **`.claude/skills/interview-coach/`** — runs one full mock interview round
  end to end (ask round → question → answer → rubric score)
- **`.claude/commands/report.md`** — `/report` summarizes practice history
  from `data/results.json`
- **`mcp/server.py`** — an MCP server (`interview-guides`) exposing the
  `resources/` guides as `list_guides()` / `get_guide(name)` tools.
  `.mcp.json` launches it with the bare `python` on `PATH`, so activate the
  venv (see "How to run") in whatever shell starts your MCP client first —
  otherwise `fastmcp` won't be importable

See [CLAUDE.md](CLAUDE.md) for full conventions and guardrails.
