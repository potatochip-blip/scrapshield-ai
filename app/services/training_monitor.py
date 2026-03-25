from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import orjson

from app.core.config import get_settings


def _events_path() -> Path:
    settings = get_settings()
    return Path(getattr(settings, "training_events_path", "data/training_events.jsonl"))


def _alerts_path() -> Path:
    settings = get_settings()
    return Path(getattr(settings, "training_alerts_path", "data/training_alerts.jsonl"))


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


def log_training_event(payload: Dict[str, Any]) -> None:
    _append_jsonl(_events_path(), payload)


def log_training_alerts(alerts: List[Dict[str, Any]]) -> None:
    path = _alerts_path()
    for alert in alerts:
        _append_jsonl(path, alert)


def recent_training_events(limit: int = 20) -> List[Dict[str, Any]]:
    return _read_jsonl(_events_path(), limit=limit)


def recent_training_alerts(limit: int = 20) -> List[Dict[str, Any]]:
    return _read_jsonl(_alerts_path(), limit=limit)


def training_guard_stats() -> Dict[str, Any]:
    alerts = _read_jsonl(_alerts_path(), limit=None)
    events = _read_jsonl(_events_path(), limit=None)

    alert_severity_counts: Dict[str, int] = {}
    for alert in alerts:
        severity = alert.get("severity", "UNKNOWN")
        alert_severity_counts[severity] = alert_severity_counts.get(severity, 0) + 1

    decision_counts: Dict[str, int] = {}
    recent_run_ids: List[str] = []
    seen_run_ids = set()

    for event in events:
        decision = event.get("decision", "UNKNOWN")
        decision_counts[decision] = decision_counts.get(decision, 0) + 1

        run_id = event.get("training_run_id")
        if run_id and run_id not in seen_run_ids:
            recent_run_ids.append(run_id)
            seen_run_ids.add(run_id)

    return {
        "alerts_count": len(alerts),
        "events_count": len(events),
        "alert_severity_counts": alert_severity_counts,
        "decision_counts": decision_counts,
        "recent_training_run_ids": recent_run_ids[:10],
    }
