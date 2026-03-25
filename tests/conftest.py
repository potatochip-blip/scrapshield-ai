import shutil
from pathlib import Path

import pytest

from app.core.config import get_settings


@pytest.fixture(autouse=True)
def isolated_test_storage(tmp_path, monkeypatch):
    runtime_dir = tmp_path / "runtime"
    runtime_dir.mkdir(parents=True, exist_ok=True)

    vector_store_path = runtime_dir / "vector_store.json"
    audit_log_path = runtime_dir / "audit.jsonl"
    passport_store_path = runtime_dir / "passports.jsonl"
    training_events_path = runtime_dir / "training_events.jsonl"
    training_alerts_path = runtime_dir / "training_alerts.jsonl"
    domain_policy_path = runtime_dir / "domain_policy.json"

    source_domain_policy = Path("data/domain_policy.json")
    if source_domain_policy.exists():
        shutil.copyfile(source_domain_policy, domain_policy_path)
    else:
        domain_policy_path.write_text(
            '{"allowlist": {}, "watchlist": {}, "blocklist": {}}',
            encoding="utf-8",
        )

    monkeypatch.setenv("VECTOR_STORE_PATH", str(vector_store_path))
    monkeypatch.setenv("AUDIT_LOG_PATH", str(audit_log_path))
    monkeypatch.setenv("PASSPORT_STORE_PATH", str(passport_store_path))
    monkeypatch.setenv("DOMAIN_POLICY_PATH", str(domain_policy_path))
    monkeypatch.setenv("TRAINING_EVENTS_PATH", str(training_events_path))
    monkeypatch.setenv("TRAINING_ALERTS_PATH", str(training_alerts_path))

    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
