from __future__ import annotations

from pathlib import Path
from typing import List

import orjson

from app.core.config import get_settings
from app.models.pretrain import DataPassport


def persist_passport(passport: DataPassport) -> None:
    settings = get_settings()
    path = Path(settings.passport_store_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("ab") as f:
        f.write(orjson.dumps(passport.model_dump(mode="json")))
        f.write(b"\n")


def recent_passports(limit: int = 10) -> List[DataPassport]:
    settings = get_settings()
    path = Path(settings.passport_store_path)

    if not path.exists():
        return []

    lines = [line for line in path.read_bytes().splitlines() if line.strip()]
    if not lines:
        return []

    selected = lines[-limit:]
    passports = [DataPassport(**orjson.loads(line)) for line in selected]
    passports.reverse()
    return passports


def passport_store_stats() -> dict:
    settings = get_settings()
    path = Path(settings.passport_store_path)

    if not path.exists():
        return {"path": str(path), "records": 0}

    lines = [line for line in path.read_bytes().splitlines() if line.strip()]
    return {
        "path": str(path),
        "records": len(lines),
    }
