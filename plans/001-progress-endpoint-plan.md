# Plan: add `GET /progress`

## Context
The user wants a new read-only endpoint that summarizes practice activity from
`data/results.json`: how many rounds have been practised, and the average
total score. No code is to be written yet — this is the plan only.

Key fact from the codebase tour: `app/data.save_result()` already exists but
is **never called anywhere** (`/score` in `app/main.py` is still a hardcoded
placeholder, not wired to `scoring.score_answer()`), and `data/results.json`
is currently `[]`. So `/progress` is being designed against a record shape
that nothing in the repo actually produces yet — this drives most of the
risk below.

## 1. Files to change

- **`app/models.py`** — add a `ProgressResponse` model (mirrors the existing
  `ScoreResponse`/`CategoryScore` style): e.g. `rounds_practiced: int`,
  `average_score: float`.
- **`app/data.py`** — add `load_results()` (pure I/O, same pattern as
  `load_questions()`/`load_rubric()`: read `results.json`, return the raw
  list). Keep this the *only* place that touches the file, per the
  "disk access only through `app/data.py`" convention in CLAUDE.md.
- **`app/data.py` (or `app/scoring.py`)** — add one aggregation function,
  e.g. `load_progress()` in `data.py`, that calls `load_results()` and
  reduces it to `(rounds_practiced, average_score)`. I'd put it next to
  `load_rounds()` since it's the same shape of problem ("derive a summary
  from stored JSON"), not a scoring computation.
- **`app/main.py`** — add `GET /progress`, calling `data.load_progress()` and
  returning a `ProgressResponse`. Stays a thin handler, consistent with the
  other routes.
- **`tests/test_basic.py`** — add tests for: empty `results.json` (current
  real state), and a seeded multi-record case. Per the CLAUDE.md guardrail,
  these must not write to the real `data/results.json` — they'll need to
  monkeypatch `config.DATA_DIR` (or the `DATA_DIR` reference `data.py` uses)
  to point at a temp file.

## 2. Order of implementation

1. `ProgressResponse` in `models.py` — nails down the contract first.
2. `load_results()` + `load_progress()` in `data.py` — pure functions,
   testable without FastAPI at all.
3. In `load_progress()`, explicitly handle the zero-records case before
   writing any averaging logic: if `load_results()` returns `[]`,
   short-circuit and return `rounds_practiced=0`, `average_score=0.0`
   without ever dividing by the record count. This is written as its own
   guarded branch (not just "trust the math works out"), since this is also
   the real current state of `data/results.json`.
4. Unit tests for `load_progress()` directly (empty list, several records)
   before touching the route — cheapest place to catch the aggregation bugs.
5. Wire `GET /progress` in `main.py`.
6. One endpoint-level test (`TestClient`) hitting `GET /progress` against
   the empty real `data/results.json`, asserting `200` and the zero-state
   values — this is the one test that exercises the route itself, on top
   of the unit tests on `load_progress()`.
7. Run `pytest -q`, then start the app and hit `/progress` via `/docs`.

## 3. What could break / easy to get wrong

- **Division by zero on empty results.** Today `results.json` is `[]`, so
  the very first thing anyone will see is the empty case — `average_score`
  needs a defined value (0.0? `null`?) when there are zero records, or the
  endpoint will 500 on first use.
- **No schema on result records.** `save_result()` takes a bare `dict`, so
  nothing guarantees every record has the keys we assume (`round`, `total`).
  If any record is missing a key or has the wrong type, `load_progress()`
  will throw instead of degrading gracefully.
- **Ambiguous metric: "rounds practised."** Could mean (a) count of
  *distinct* round names that appear at least once, or (b) total number of
  scored attempts (records) regardless of round. These give very different
  numbers and the endpoint needs to pick one on purpose, not by accident of
  implementation.
- **Ambiguous metric: "average total score."** Average of each record's
  `total` field across all attempts, vs. average per round then averaged
  across rounds (weights multi-attempt rounds differently). Easy to
  implement the wrong one without noticing, since both compile and both
  "look right" on a small sample.
- **Test isolation.** If a test seeds sample records into the real
  `data/results.json` instead of a monkeypatched path, it permanently
  pollutes the data file (explicitly called out as a guardrail in
  CLAUDE.md) — easy to get wrong by copy-pasting the `TestClient` pattern
  from the existing tests without adding the monkeypatch.

## 4. Single riskiest assumption

**That a "result" record has a stable shape at all.** Since `save_result()`
is dead code and `/score` doesn't call it yet, `/progress` is being built
against a file format that is pure speculation — not something validated by
any Pydantic model or exercised by any existing code path. My working
assumption, to be confirmed before implementation: each record is a flat
dict with at least `round: str` and `total: int` (i.e. roughly
`ScoreResponse` plus `round`), "rounds practised" = count of **distinct**
round names present, and "average total score" = mean of `total` across
**all** records (not averaged per-round first). If `/score` later gets
wired up with a different record shape, `/progress` breaks silently or
loudly depending on how defensively `load_progress()` is written.

## Verification

- `pytest -q` — new unit tests for `load_progress()` (empty + seeded cases)
  and the new `/progress` endpoint test, plus the existing suite staying
  green.
- Manual check: `uvicorn app.main:app --reload`, open `/docs`, call
  `GET /progress` with the real (currently empty) `data/results.json` and
  confirm it returns `200` with sane zero-state values instead of a 500.
- Manual check with seeded data: temporarily drop a couple of sample
  records into `data/results.json` (or rely on the monkeypatched test), hit
  `/progress` again, and hand-verify the two numbers against the raw
  records before reverting the file.
