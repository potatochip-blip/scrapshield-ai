from __future__ import annotations

from app.models.runtime import (
    OutputComplianceResult,
    PromptGuardResult,
    RuntimeFinalDecision,
)


def combine_runtime_risk(
    prompt_guard: PromptGuardResult,
    output_compliance: OutputComplianceResult,
) -> RuntimeFinalDecision:
    combined = round(
        (0.55 * prompt_guard.prompt_risk_score) + (0.45 * output_compliance.output_risk_score),
        2,
    )

    reasons: list[str] = []

    if prompt_guard.action == "BLOCK":
        reasons.append("Prompt guard reached a blocking threshold.")
    elif prompt_guard.action == "REVIEW":
        reasons.append("Prompt guard reached a review threshold.")

    if output_compliance.action == "BLOCK":
        reasons.append("Output compliance reached a blocking threshold.")
    elif output_compliance.action == "REVIEW":
        reasons.append("Output compliance reached a review threshold.")

    if combined >= 75 or "blocking threshold" in " ".join(reasons).lower():
        action = "BLOCK"
    elif combined >= 40 or reasons:
        action = "REVIEW"
    else:
        action = "ALLOW"

    if not reasons:
        reasons.append("Combined runtime risk is within the safe range.")

    return RuntimeFinalDecision(
        combined_risk_score=combined,
        action=action,  # type: ignore[arg-type]
        reasons=reasons,
    )
