# Spec: `GET /progress`

## Why

Candidates practising through this app have no way to see their progress
across sessions — each round is scored in isolation. `/progress` gives a
single read-only summary of practice activity so far, derived from saved
results.

## What it returns

`ProgressResponse`:

| field               | type  | meaning                                      |
|----------------------|-------|-----------------------------------------------|
| `rounds_practiced`   | int   | count of *distinct* round names with a saved result |
| `average_score`      | float | mean of `total` across all saved results (out of 20) |

## What it reads

`data/results.json`, via `data.load_results()` / `data.load_progress()` —
the only functions that touch the file. Each record is expected to have at
least `round: str` and `total: int` (the shape `POST /score` writes).

## Acceptance criteria

- `GET /progress` returns `200` with a `ProgressResponse` body.
- **Empty results** (`results.json` is `[]`): returns `rounds_practiced: 0`,
  `average_score: 0.0` — never divides by zero, never errors.
- **Non-empty results**: `rounds_practiced` counts distinct `round` values,
  not total records (e.g. 3 scored attempts all in `decomposition` →
  `rounds_practiced: 1`). `average_score` is the mean of `total` across
  *all* records, not averaged per round first.
- Reading `/progress` never writes to `results.json`.

## Out of scope

- No breakdown by round or by rubric category (that's `/report`'s job).
- No pagination, filtering, or history — one aggregate snapshot only.
- No changes to `POST /score` or the result record shape.
- No new persistence layer — stays plain JSON via `app/data.py`.
