from __future__ import annotations

import json
from pathlib import Path

from spark_researcher.failures import surprise_status


def test_surprise_status_handles_naive_created_at(tmp_path: Path) -> None:
    runtime_root = tmp_path
    registry = runtime_root / "artifacts" / "failures" / "registry.jsonl"
    registry.parent.mkdir(parents=True, exist_ok=True)
    registry.write_text(
        json.dumps(
            {
                "created_at": "2026-05-20T21:00:00",  # tz-naive on purpose
                "failure_type": "demo",
                "summary": "legacy naive timestamp",
                "surface": "runner",
                "domain": "spark",
                "severity": "warn",
                "novelty_key": "demo",
                "evidence": [],
                "trace_id": None,
                "metadata": {},
            }
        )
        + "\n",
        encoding="utf-8",
    )

    # Used to raise `TypeError: can't subtract offset-naive and offset-aware datetimes`
    # which crashed advisory/candidates/frontier pipelines that call surprise_status.
    result = surprise_status(runtime_root)

    assert result["failure_count"] == 1
    priorities = result["priorities"]
    assert len(priorities) == 1
    assert priorities[0]["domain"] == "spark"
    assert priorities[0]["surface"] == "runner"
    assert priorities[0]["count"] == 1
    assert isinstance(priorities[0]["surprise_score"], float)


def test_surprise_status_mixes_naive_and_aware_records(tmp_path: Path) -> None:
    runtime_root = tmp_path
    registry = runtime_root / "artifacts" / "failures" / "registry.jsonl"
    registry.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        {
            "created_at": "2026-05-20T21:00:00",  # naive
            "failure_type": "demo_a",
            "summary": "legacy row",
            "surface": "runner",
            "domain": "spark",
            "severity": "warn",
            "novelty_key": "demo_a",
            "evidence": [],
            "trace_id": None,
            "metadata": {},
        },
        {
            "created_at": "2026-05-20T22:00:00+00:00",  # aware
            "failure_type": "demo_b",
            "summary": "new row",
            "surface": "runner",
            "domain": "spark",
            "severity": "warn",
            "novelty_key": "demo_b",
            "evidence": [],
            "trace_id": None,
            "metadata": {},
        },
    ]
    registry.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")

    result = surprise_status(runtime_root)
    assert result["failure_count"] == 2
    assert result["priorities"][0]["count"] == 2
