from pydantic import BaseModel

from app.core.config import get_settings


class PolicyDecision(BaseModel):
    decision: str
    reasons: list[str]
    policy_flags: dict


def evaluate_policy(
    detected_license: str,
    duplicate_risk_score: float,
    trust_score: float,
    source_status: str,
    provenance_confidence: float,
) -> PolicyDecision:
    settings = get_settings()
    reasons: list[str] = []
    decision = "ALLOW"

    if settings.policy_block_blocklisted_domain and source_status == "BLOCKLISTED":
        decision = "BLOCK"
        reasons.append("Policy blocked blocklisted source domain")

    if settings.policy_block_proprietary_license and detected_license == "PROPRIETARY":
        decision = "BLOCK"
        reasons.append("Policy blocked proprietary licensed content")

    if settings.policy_block_unknown_license and detected_license == "UNKNOWN":
        decision = "BLOCK"
        reasons.append("Policy blocked unknown license content")

    if duplicate_risk_score >= settings.policy_max_block_duplicate_score:
        decision = "BLOCK"
        reasons.append("Policy blocked highly duplicated content")

    elif duplicate_risk_score >= settings.policy_max_review_duplicate_score and decision != "BLOCK":
        decision = "REVIEW"
        reasons.append("Policy flagged near-duplicate content for review")

    if (
        settings.policy_review_watchlisted_domain
        and source_status == "WATCHLISTED"
        and decision != "BLOCK"
    ):
        decision = "REVIEW"
        reasons.append("Policy flagged watchlisted domain for review")

    if provenance_confidence < settings.policy_min_provenance_confidence and decision != "BLOCK":
        decision = "REVIEW"
        reasons.append("Policy flagged low provenance confidence for review")

    if trust_score < 55 and decision != "BLOCK":
        decision = "REVIEW"
        reasons.append("Low trust score triggered manual review")

    if not reasons:
        reasons.append("Policy checks passed")

    return PolicyDecision(
        decision=decision,
        reasons=reasons,
        policy_flags={
            "block_unknown_license": settings.policy_block_unknown_license,
            "block_proprietary_license": settings.policy_block_proprietary_license,
            "block_blocklisted_domain": settings.policy_block_blocklisted_domain,
            "review_watchlisted_domain": settings.policy_review_watchlisted_domain,
            "min_provenance_confidence": settings.policy_min_provenance_confidence,
            "max_review_duplicate_score": settings.policy_max_review_duplicate_score,
            "max_block_duplicate_score": settings.policy_max_block_duplicate_score,
        },
    )
