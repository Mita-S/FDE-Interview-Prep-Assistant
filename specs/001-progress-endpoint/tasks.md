# Tasks: `GET /progress`

Each task is reviewable standalone — one file (or test), one diff.
All are already implemented; this maps the spec to what landed.

## 1. `ProgressResponse` model
- **File:** `app/models.py`
- **Change:** add `ProgressResponse { rounds_practiced: int, average_score: float }`.
- **Review on its own:** does the shape match the spec's table? No behavior
  to test yet — just the contract.

## 2. `load_results()` — raw read
- **File:** `app/data.py`
- **Change:** add `load_results()` returning the unfiltered list from
  `results.json`. No aggregation here.
- **Test:** none needed standalone (trivial passthrough); covered
  indirectly by task 3's tests.

## 3. `load_progress()` — aggregation + empty-case guard
- **File:** `app/data.py`
- **Change:** add `load_progress()`: short-circuits to
  `rounds_practiced=0, average_score=0.0` on empty results; otherwise
  counts distinct `round` values and means `total` across all records.
- **Test:** `test_progress_empty_results` (empty list → zero state, no
  `ZeroDivisionError`). Add one more case directly: seed 2+ records across
  2 rounds, assert both fields by hand.
- **Review on its own:** pure function, no FastAPI involved — reviewable
  by reading the function + its two test cases.

## 4. Wire `GET /progress` in `main.py`
- **File:** `app/main.py`
- **Change:** thin route calling `data.load_progress()`, returning
  `ProgressResponse`.
- **Test:** `test_progress_empty_results` (exercises the route via
  `TestClient`, not just the function).
- **Review on its own:** one line of route logic; the real behavior was
  already proven in task 3.

## 5. Route ordering in `main.py`
- **File:** `app/main.py`
- **Change:** `/progress` registered before `/score` so it doesn't sort
  last in `/docs`.
- **Review on its own:** no behavior change — diff is a cut/paste
  reorder; confirm via `/openapi.json` path order, not a test.

## Not separately tasked (out of scope, per spec)
- Per-round or per-category breakdown.
- Changes to `POST /score` or the result record shape.
