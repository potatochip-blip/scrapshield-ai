from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import orjson


_RUNTIME_CHECKS_PATH = Path("data/runtime_checks.jsonl")
_RUNTIME_REPORTS_PATH = Path("data/runtime_reports.jsonl")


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


def persist_runtime_check(payload: Dict[str, Any]) -> None:
    _append_jsonl(_RUNTIME_CHECKS_PATH, payload)


def persist_runtime_report(payload: Dict[str, Any]) -> None:
    _append_jsonl(_RUNTIME_REPORTS_PATH, payload)


def recent_runtime_checks(limit: int = 20) -> List[Dict[str, Any]]:
    return _read_jsonl(_RUNTIME_CHECKS_PATH, limit=limit)


def recent_runtime_reports(limit: int = 20) -> List[Dict[str, Any]]:
    return _read_jsonl(_RUNTIME_REPORTS_PATH, limit=limit)


def runtime_summary() -> Dict[str, Any]:
    checks = _read_jsonl(_RUNTIME_CHECKS_PATH, limit=None)
    reports = _read_jsonl(_RUNTIME_REPORTS_PATH, limit=None)

    action_counts: Dict[str, int] = {}
    prompt_action_counts: Dict[str, int] = {}
    output_action_counts: Dict[str, int] = {}
    category_counts: Dict[str, int] = {}
    recent_runtime_ids: List[str] = []
    seen_runtime_ids = set()

    total_risk = 0.0
    for check in checks:
        final_action = check.get("final_action", "UNKNOWN")
        action_counts[final_action] = action_counts.get(final_action, 0) + 1

        prompt_action = check.get("prompt_action", "UNKNOWN")
        prompt_action_counts[prompt_action] = prompt_action_counts.get(prompt_action, 0) + 1

        output_action = check.get("output_action", "UNKNOWN")
        output_action_counts[output_action] = output_action_counts.get(output_action, 0) + 1

        for category in check.get("matched_categories", []):
            category_counts[category] = category_counts.get(category, 0) + 1

        total_risk += float(check.get("combined_risk_score", 0.0))

        runtime_id = check.get("runtime_id")
        if runtime_id and runtime_id not in seen_runtime_ids:
            recent_runtime_ids.append(runtime_id)
            seen_runtime_ids.add(runtime_id)

    average_combined_risk_score = round(total_risk / len(checks), 2) if checks else 0.0

    return {
        "checks_count": len(checks),
        "reports_count": len(reports),
        "action_counts": action_counts,
        "prompt_action_counts": prompt_action_counts,
        "output_action_counts": output_action_counts,
        "category_counts": category_counts,
        "average_combined_risk_score": average_combined_risk_score,
        "recent_runtime_ids": recent_runtime_ids[:10],
    }
