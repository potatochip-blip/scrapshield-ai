from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import urlparse

import orjson

from app.core.config import get_settings
from app.models.pretrain import SourceAssessment


def _normalize_domain(source: str) -> str:
    return urlparse(source).netloc.lower().replace("www.", "")


def _load_policy() -> Dict[str, Any]:
    settings = get_settings()
    path = Path(settings.domain_policy_path)

    if not path.exists():
        return {"allowlist": {}, "watchlist": {}, "blocklist": {}}

    data = path.read_bytes()
    if not data:
        return {"allowlist": {}, "watchlist": {}, "blocklist": {}}

    return orjson.loads(data)


def _match_domain(domain: str, rules: Dict[str, Any]) -> tuple[Optional[str], Optional[Dict[str, Any]]]:
    for rule_domain, config in rules.items():
        normalized_rule = rule_domain.lower().replace("www.", "")
        if domain == normalized_rule or domain.endswith("." + normalized_rule):
            return normalized_rule, config
    return None, None


def assess_source(source: str) -> SourceAssessment:
    settings = get_settings()
    policy = _load_policy()
    domain = _normalize_domain(source)

    if not domain:
        return SourceAssessment(
            domain="",
            source_status="UNKNOWN",
            reputation_score=settings.default_domain_reputation,
            matched_rule=None,
            reasons=["No source domain could be extracted"],
        )

    for bucket, label in [
        ("blocklist", "BLOCKLISTED"),
        ("watchlist", "WATCHLISTED"),
        ("allowlist", "ALLOWLISTED"),
    ]:
        matched_rule, config = _match_domain(domain, policy.get(bucket, {}))
        if matched_rule and config:
            return SourceAssessment(
                domain=domain,
                source_status=label,
                reputation_score=float(config.get("reputation_score", settings.default_domain_reputation)),
                matched_rule=matched_rule,
                reasons=[str(config.get("reason", f"Matched {bucket} domain policy"))],
            )

    return SourceAssessment(
        domain=domain,
        source_status="UNKNOWN",
        reputation_score=settings.default_domain_reputation,
        matched_rule=None,
        reasons=["No domain policy rule matched; default source reputation applied"],
    )
