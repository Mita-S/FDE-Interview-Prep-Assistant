"""Basic tests.  Run:  pytest -q

These cover the endpoints that already work in the seed. In Module 3 (test)
you'll ADD adversarial tests for /score that reveal the compute_total() bug.
"""
from __future__ import annotations

import json

from fastapi.testclient import TestClient

from app import data, scoring
from app.main import app
from app.models import CategoryScore

client = TestClient(app)


def test_rounds_not_empty() -> None:
    resp = client.get("/rounds")
    assert resp.status_code == 200
    assert "decomposition" in resp.json()


def test_questions_for_round() -> None:
    resp = client.get("/questions", params={"round": "decomposition"})
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_questions_unknown_round_returns_404() -> None:
    resp = client.get("/questions", params={"round": "does-not-exist"})
    assert resp.status_code == 404


def test_compute_total_sums_every_category() -> None:
    """4 categories x 3 points = 12. The buggy version returns 9."""
    cats = [CategoryScore(name=n, score=3, feedback="") for n in scoring.RUBRIC_CATEGORIES]
    assert scoring.compute_total(cats) == 12


def test_score_endpoint_scores_and_saves(tmp_path, monkeypatch) -> None:
    """POST /score should return a real scorecard and append it to results.json."""
    results_path = tmp_path / "results.json"
    results_path.write_text("[]", encoding="utf-8")
    monkeypatch.setattr(data, "DATA_DIR", tmp_path)

    resp = client.post(
        "/score",
        json={"round": "decomposition", "question_id": "d1", "answer": "line one\nline two"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == sum(c["score"] for c in body["categories"])

    saved = json.loads(results_path.read_text(encoding="utf-8"))
    assert len(saved) == 1
    assert saved[0]["round"] == "decomposition"


def test_progress_empty_results(tmp_path, monkeypatch) -> None:
    """GET /progress on an empty results.json must not divide by zero."""
    results_path = tmp_path / "results.json"
    results_path.write_text("[]", encoding="utf-8")
    monkeypatch.setattr(data, "DATA_DIR", tmp_path)

    resp = client.get("/progress")
    assert resp.status_code == 200
    assert resp.json() == {"rounds_practiced": 0, "average_score": 0.0}


def test_progress_counts_distinct_rounds_and_means_total(tmp_path, monkeypatch) -> None:
    """3 records, 2 distinct rounds: rounds_practiced counts rounds, not records."""
    results_path = tmp_path / "results.json"
    results_path.write_text(
        json.dumps(
            [
                {"round": "decomposition", "total": 10},
                {"round": "decomposition", "total": 20},
                {"round": "behavioral", "total": 15},
            ]
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(data, "DATA_DIR", tmp_path)

    resp = client.get("/progress")
    assert resp.status_code == 200
    assert resp.json() == {"rounds_practiced": 2, "average_score": 15.0}
