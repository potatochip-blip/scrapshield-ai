from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import orjson

from app.core.config import get_settings


def _evaluations_path() -> Path:
    settings = get_settings()
    return Path(getattr(settings, "posttrain_evaluations_path", "data/posttrain_evaluations.jsonl"))


def _reports_path() -> Path:
    settings = get_settings()
    return Path(getattr(settings, "posttrain_reports_path", "data/posttrain_reports.jsonl"))


def _append_jsonl(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("ab") as f:
        f.write(orjson.dumps(payload))
        f.write(b"\n")


def _read_jsonl(path: Path, limit: int | None = None) -> List[Dict[str, Any]]:
    if not path.exists():
        return []

    rows: List[Dict[str, Any]] = []
    with path.open("rb") as f:
        for raw_line in f:
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            rows.append(orjson.loads(raw_line))

    rows.reverse()
    if limit is not None:
        return rows[:limit]
    return rows


def log_posttrain_evaluation(payload: Dict[str, Any]) -> None:
    _append_jsonl(_evaluations_path(), payload)


def log_posttrain_report(payload: Dict[str, Any]) -> None:
    _append_jsonl(_reports_path(), payload)


def recent_posttrain_evaluations(limit: int = 20) -> List[Dict[str, Any]]:
    return _read_jsonl(_evaluations_path(), limit=limit)


def recent_posttrain_reports(limit: int = 20) -> List[Dict[str, Any]]:
    return _read_jsonl(_reports_path(), limit=limit)


def posttrain_integrity_summary() -> Dict[str, Any]:
    evaluations = _read_jsonl(_evaluations_path(), limit=None)
    reports = _read_jsonl(_reports_path(), limit=None)

    action_counts: Dict[str, int] = {}
    leakage_label_counts: Dict[str, int] = {}
    recent_evaluation_ids: List[str] = []
    seen_ids = set()

    integrity_scores: List[float] = []
    high_risk_evaluations = 0

    for event in evaluations:
        action = event.get("integrity_action", "UNKNOWN")
        action_counts[action] = action_counts.get(action, 0) + 1

        leakage_label = event.get("leakage_label", "UNKNOWN")
        leakage_label_counts[leakage_label] = leakage_label_counts.get(leakage_label, 0) + 1

        score = float(event.get("integrity_score", 0.0))
        integrity_scores.append(score)

        if event.get("leakage_risk") == "HIGH" or action == "BLOCK":
            high_risk_evaluations += 1

        evaluation_id = event.get("evaluation_id")
        if evaluation_id and evaluation_id not in seen_ids:
            recent_evaluation_ids.append(evaluation_id)
            seen_ids.add(evaluation_id)

    avg_score = 0.0
    if integrity_scores:
        avg_score = round(sum(integrity_scores) / len(integrity_scores), 2)

    return {
        "evaluations_count": len(evaluations),
        "reports_count": len(reports),
        "action_counts": action_counts,
        "leakage_label_counts": leakage_label_counts,
        "average_integrity_score": avg_score,
        "high_risk_evaluations": high_risk_evaluations,
        "recent_evaluation_ids": recent_evaluation_ids[:10],
    }
