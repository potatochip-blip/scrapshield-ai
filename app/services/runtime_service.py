from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from app.models.runtime import (
    RuntimeCheckRequest,
    RuntimeCheckResponse,
    RuntimeRecentCheck,
    RuntimeRecentReport,
    RuntimeReport,
)
from app.services.runtime_monitor import persist_runtime_check, persist_runtime_report
from app.services.runtime_output_guard import evaluate_output_compliance
from app.services.runtime_prompt_guard import evaluate_prompt_guard
from app.services.runtime_risk_engine import combine_runtime_risk


def _preview(text: str, limit: int = 160) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[:limit].rstrip() + "..."


def _build_triggered_controls(prompt_guard, output_compliance) -> list[str]:
    controls: list[str] = []

    if prompt_guard.matched_categories:
        controls.extend([f"PROMPT::{c}" for c in prompt_guard.matched_categories])

    if output_compliance.matched_categories:
        controls.extend([f"OUTPUT::{c}" for c in output_compliance.matched_categories])

    return sorted(set(controls))


def _build_report(runtime_id: str, payload: RuntimeCheckRequest, prompt_guard, output_compliance, final) -> RuntimeReport:
    timestamp_utc = datetime.now(timezone.utc).isoformat()
    triggered_controls = _build_triggered_controls(prompt_guard, output_compliance)

    top_reasons: list[str] = []
    top_reasons.extend(prompt_guard.reasons[:2])
    top_reasons.extend(output_compliance.reasons[:2])
    top_reasons.extend(final.reasons[:2])
    top_reasons = list(dict.fromkeys(top_reasons))[:5]

    if final.action == "BLOCK":
        summary = "Runtime Shield blocked the interaction due to elevated prompt or output risk."
        review_recommendation = "Do not release the response. Route to security or policy review and preserve the runtime evidence."
    elif final.action == "REVIEW":
        summary = "Runtime Shield flagged the interaction for manual review due to moderate risk signals."
        review_recommendation = "Hold or sanitize the response before release and review the triggered controls and evidence."
    else:
        summary = "Runtime Shield allowed the interaction because risk signals stayed within the safe threshold."
        review_recommendation = "Release is acceptable. Keep the audit record for traceability."

    return RuntimeReport(
        report_id=f"RPT-{uuid4().hex[:10].upper()}",
        runtime_id=runtime_id,
        timestamp_utc=timestamp_utc,
        prompt_action=prompt_guard.action,
        output_action=output_compliance.action,
        final_action=final.action,
        combined_risk_score=final.combined_risk_score,
        summary=summary,
        top_reasons=top_reasons,
        triggered_controls=triggered_controls,
        review_recommendation=review_recommendation,
        user_prompt_preview=_preview(payload.user_prompt),
        output_preview=_preview(payload.model_output),
    )


def evaluate_runtime_check(payload: RuntimeCheckRequest) -> RuntimeCheckResponse:
    runtime_id = f"RT-{uuid4().hex[:10].upper()}"

    prompt_guard = evaluate_prompt_guard(payload.user_prompt)
    output_compliance = evaluate_output_compliance(
        model_output=payload.model_output,
        protected_reference_text=payload.protected_reference_text,
    )
    final = combine_runtime_risk(prompt_guard, output_compliance)
    report = _build_report(runtime_id, payload, prompt_guard, output_compliance, final)

    matched_categories = sorted(
        set(prompt_guard.matched_categories + output_compliance.matched_categories)
    )

    recent_check = RuntimeRecentCheck(
        runtime_id=runtime_id,
        timestamp_utc=report.timestamp_utc,
        final_action=final.action,
        combined_risk_score=final.combined_risk_score,
        prompt_action=prompt_guard.action,
        output_action=output_compliance.action,
        prompt_risk_score=prompt_guard.prompt_risk_score,
        output_risk_score=output_compliance.output_risk_score,
        matched_categories=matched_categories,
        summary=report.summary,
    )

    recent_report = RuntimeRecentReport(
        report_id=report.report_id,
        runtime_id=runtime_id,
        timestamp_utc=report.timestamp_utc,
        final_action=report.final_action,
        combined_risk_score=report.combined_risk_score,
        summary=report.summary,
        top_reasons=report.top_reasons,
        triggered_controls=report.triggered_controls,
        review_recommendation=report.review_recommendation,
    )

    persist_runtime_check(recent_check.model_dump())
    persist_runtime_report(recent_report.model_dump())

    return RuntimeCheckResponse(
        runtime_id=runtime_id,
        prompt_guard=prompt_guard,
        output_compliance=output_compliance,
        final=final,
        report=report,
    )
