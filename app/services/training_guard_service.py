from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import Dict, List
from uuid import uuid4

from app.models.pretrain import DatasetScanRequest
from app.models.training_guard import (
    RepeatedConcentrationRecord,
    TrainingGuardBatchInsights,
    TrainingGuardBatchRequest,
    TrainingGuardBatchResponse,
    TrainingGuardBatchSummary,
    TrainingGuardEvaluateItemRequest,
    TrainingGuardItemResult,
)
from app.services.alert_engine import generate_alerts
from app.services.gatekeeper import evaluate_gatekeeper
from app.services.passport_service import build_passport_response
from app.services.poison_detector import detect_poisoning
from app.services.training_monitor import log_training_alerts, log_training_event


_SEVERITY_ORDER = {
    "LOW": 1,
    "MEDIUM": 2,
    "HIGH": 3,
    "CRITICAL": 4,
}


def evaluate_training_guard_item(
    payload: TrainingGuardEvaluateItemRequest,
) -> TrainingGuardItemResult:
    scan_request = DatasetScanRequest(
        source=payload.item.source,
        content_type=payload.item.content_type,
        content=payload.item.content,
        metadata=payload.item.metadata,
    )

    pretrain_result = build_passport_response(scan_request)
    poison_result = detect_poisoning(payload.item.content)
    gatekeeper_result = evaluate_gatekeeper(pretrain_result, poison_result)

    alerts = generate_alerts(
        training_run_id=payload.training_run_id,
        item_id=payload.item.item_id,
        passport=pretrain_result.passport,
        poison_result=poison_result,
        gatekeeper_result=gatekeeper_result,
    )

    result = TrainingGuardItemResult(
        training_run_id=payload.training_run_id,
        model_name=payload.model_name,
        item_id=payload.item.item_id,
        passport=pretrain_result.passport,
        poison=poison_result,
        gatekeeper=gatekeeper_result,
        alerts=alerts,
    )

    log_training_alerts([a.model_dump() for a in alerts])

    log_training_event(
        {
            "event_id": f"TE-{uuid4().hex[:10].upper()}",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "training_run_id": payload.training_run_id,
            "model_name": payload.model_name,
            "item_id": payload.item.item_id,
            "passport_id": pretrain_result.passport.passport_id,
            "decision": gatekeeper_result.decision,
            "training_risk_score": gatekeeper_result.training_risk_score,
            "poison_score": poison_result.poison_score,
            "trust_score": pretrain_result.passport.trust_score,
            "source_status": getattr(pretrain_result.passport, "source_status", "UNKNOWN"),
            "alert_ids": [a.alert_id for a in alerts],
        }
    )

    return result


def _repeat_records(items: List[TrainingGuardItemResult], attr: str) -> List[RepeatedConcentrationRecord]:
    counter = Counter(getattr(item.passport, attr) for item in items)
    members: Dict[str, List[str]] = defaultdict(list)

    for item in items:
        members[getattr(item.passport, attr)].append(item.item_id)

    results: List[RepeatedConcentrationRecord] = []
    for key, count in counter.items():
        if count >= 2:
            results.append(
                RepeatedConcentrationRecord(
                    key=str(key),
                    count=count,
                    item_ids=members[key],
                )
            )

    results.sort(key=lambda x: (-x.count, x.key))
    return results


def evaluate_training_guard_batch(
    payload: TrainingGuardBatchRequest,
) -> TrainingGuardBatchResponse:
    item_results = [
        evaluate_training_guard_item(
            TrainingGuardEvaluateItemRequest(
                training_run_id=payload.training_run_id,
                model_name=payload.model_name,
                item=item,
            )
        )
        for item in payload.items
    ]

    alerts = [alert for item in item_results for alert in item.alerts]

    allow_count = sum(1 for item in item_results if item.gatekeeper.decision == "ALLOW")
    review_count = sum(1 for item in item_results if item.gatekeeper.decision == "REVIEW")
    block_count = sum(1 for item in item_results if item.gatekeeper.decision == "BLOCK")

    repeated_domains = _repeat_records(item_results, "source_domain")
    repeated_sources = _repeat_records(item_results, "source")
    repeated_fingerprints = _repeat_records(item_results, "fingerprint")

    highest_severity = "LOW"
    for alert in alerts:
        if _SEVERITY_ORDER[alert.severity] > _SEVERITY_ORDER[highest_severity]:
            highest_severity = alert.severity

    overall_decision = "ALLOW"
    if any(alert.severity == "CRITICAL" for alert in alerts) or block_count > 0:
        overall_decision = "BLOCK"
    elif review_count > 0:
        overall_decision = "REVIEW"

    overall_risk_score = max((item.gatekeeper.training_risk_score for item in item_results), default=0.0)

    if repeated_domains:
        overall_risk_score += 3.0
    if repeated_sources:
        overall_risk_score += 3.0
    if repeated_fingerprints:
        overall_risk_score += 6.0

    overall_risk_score = round(min(100.0, overall_risk_score), 2)

    return TrainingGuardBatchResponse(
        training_run_id=payload.training_run_id,
        model_name=payload.model_name,
        overall_decision=overall_decision,
        overall_risk_score=overall_risk_score,
        summary=TrainingGuardBatchSummary(
            total_items=len(item_results),
            allow_count=allow_count,
            review_count=review_count,
            block_count=block_count,
        ),
        alerts=alerts,
        insights=TrainingGuardBatchInsights(
            repeated_domains=repeated_domains,
            repeated_sources=repeated_sources,
            repeated_fingerprints=repeated_fingerprints,
            highest_severity=highest_severity,
        ),
        items=item_results,
    )
