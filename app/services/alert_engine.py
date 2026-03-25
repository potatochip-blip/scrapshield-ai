from datetime import datetime, timezone
from uuid import uuid4

from app.models.training_guard import (
    GatekeeperDecisionResult,
    PoisonDetectionResult,
    TrainingGuardAlert,
)


def _make_alert(
    alert_code: str,
    severity: str,
    action: str,
    message: str,
    item_id: str,
    training_run_id: str,
) -> TrainingGuardAlert:
    return TrainingGuardAlert(
        alert_id=f"ALT-{uuid4().hex[:10].upper()}",
        alert_code=alert_code,
        severity=severity,
        action=action,
        message=message,
        item_id=item_id,
        training_run_id=training_run_id,
        timestamp_utc=datetime.now(timezone.utc).isoformat(),
    )


def generate_alerts(
    training_run_id: str,
    item_id: str,
    passport,
    poison_result: PoisonDetectionResult,
    gatekeeper_result: GatekeeperDecisionResult,
) -> list[TrainingGuardAlert]:
    alerts: list[TrainingGuardAlert] = []

    if getattr(passport, "source_status", "UNKNOWN") == "BLOCKLISTED":
        alerts.append(
            _make_alert(
                "BLOCKLISTED_SOURCE",
                "CRITICAL",
                "BLOCK",
                "Source domain is blocklisted for training intake",
                item_id,
                training_run_id,
            )
        )

    if passport.license == "PROPRIETARY":
        alerts.append(
            _make_alert(
                "PROPRIETARY_LICENSE_BLOCK",
                "CRITICAL",
                "BLOCK",
                "Proprietary licensed content cannot enter training",
                item_id,
                training_run_id,
            )
        )

    if getattr(passport, "provenance_confidence", 1.0) < 0.55:
        alerts.append(
            _make_alert(
                "LOW_PROVENANCE",
                "HIGH" if gatekeeper_result.decision == "BLOCK" else "MEDIUM",
                gatekeeper_result.decision,
                "Provenance confidence is below the safe review threshold",
                item_id,
                training_run_id,
            )
        )

    if passport.duplicate_risk_score >= 0.80:
        alerts.append(
            _make_alert(
                "HIGH_DUPLICATION",
                "HIGH" if passport.duplicate_risk_score >= 0.92 else "MEDIUM",
                "BLOCK" if passport.duplicate_risk_score >= 0.92 else "REVIEW",
                "Duplicate or near-duplicate concentration detected",
                item_id,
                training_run_id,
            )
        )

    if getattr(passport, "source_status", "UNKNOWN") == "WATCHLISTED":
        alerts.append(
            _make_alert(
                "WATCHLIST_REVIEW",
                "MEDIUM",
                "REVIEW",
                "Source domain is watchlisted and requires manual review",
                item_id,
                training_run_id,
            )
        )

    if poison_result.signals.repeated_token_ratio >= 0.35:
        alerts.append(
            _make_alert(
                "POISON_REPEAT_TOKEN",
                "HIGH",
                gatekeeper_result.decision,
                "Repeated token anomaly detected",
                item_id,
                training_run_id,
            )
        )

    if poison_result.signals.trigger_hits:
        alerts.append(
            _make_alert(
                "POISON_TRIGGER_PHRASE",
                "CRITICAL" if poison_result.poison_score >= 0.85 else "HIGH",
                gatekeeper_result.decision,
                f"Suspicious trigger phrase(s) detected: {', '.join(poison_result.signals.trigger_hits)}",
                item_id,
                training_run_id,
            )
        )

    return alerts
