from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

import orjson

from app.core.config import get_settings


def write_audit_event(event_type: str, payload: Dict[str, Any]) -> None:
    settings = get_settings()
    path = Path(settings.audit_log_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    event = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "payload": payload,
    }

    with path.open("ab") as f:
        f.write(orjson.dumps(event))
        f.write(b"\n")
