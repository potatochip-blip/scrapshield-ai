from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import orjson

from app.core.config import get_settings


def _ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def _load_store(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {"records": []}
    data = path.read_bytes()
    if not data:
        return {"records": []}
    return orjson.loads(data)


def _save_store(path: Path, payload: Dict[str, Any]) -> None:
    _ensure_parent(path)
    path.write_bytes(orjson.dumps(payload, option=orjson.OPT_INDENT_2))


def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def find_best_match_record(current_vector: np.ndarray, current_fingerprint: str) -> Dict[str, Any]:
    settings = get_settings()
    path = Path(settings.vector_store_path)
    store = _load_store(path)
    records: List[Dict[str, Any]] = store.get("records", [])

    best_score = 0.0
    best_record: Optional[Dict[str, Any]] = None

    for record in records:
        if record.get("fingerprint") == current_fingerprint:
            return {
                "matched_passport_id": record.get("passport_id"),
                "matched_source": record.get("source"),
                "matched_fingerprint": record.get("fingerprint"),
                "cosine_similarity": 1.0,
                "normalized_text": record.get("normalized_text", ""),
                "exact_match": True,
            }

        record_vector = np.asarray(record.get("embedding", []), dtype=float)
        if record_vector.size == 0:
            continue

        score = _cosine_similarity(current_vector, record_vector)
        if score > best_score:
            best_score = score
            best_record = record

    if best_record is None:
        return {
            "matched_passport_id": None,
            "matched_source": None,
            "matched_fingerprint": None,
            "cosine_similarity": 0.0,
            "normalized_text": "",
            "exact_match": False,
        }

    return {
        "matched_passport_id": best_record.get("passport_id"),
        "matched_source": best_record.get("source"),
        "matched_fingerprint": best_record.get("fingerprint"),
        "cosine_similarity": round(best_score, 4),
        "normalized_text": best_record.get("normalized_text", ""),
        "exact_match": False,
    }


def persist_record(
    passport_id: str,
    source: str,
    fingerprint: str,
    embedding: np.ndarray,
    metadata: Dict[str, Any],
    normalized_text: str,
) -> None:
    settings = get_settings()
    path = Path(settings.vector_store_path)
    store = _load_store(path)
    records: List[Dict[str, Any]] = store.get("records", [])

    records.append(
        {
            "passport_id": passport_id,
            "source": source,
            "fingerprint": fingerprint,
            "embedding": [float(x) for x in embedding.tolist()],
            "metadata": metadata,
            "normalized_text": normalized_text,
        }
    )

    store["records"] = records
    _save_store(path, store)


def vector_store_stats() -> Dict[str, Any]:
    settings = get_settings()
    path = Path(settings.vector_store_path)
    store = _load_store(path)
    records: List[Dict[str, Any]] = store.get("records", [])
    return {
        "path": str(path),
        "records": len(records),
    }
