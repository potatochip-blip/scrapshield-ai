from app.core.config import get_settings
from app.models.pretrain import DatasetScanResponse
from app.models.training_guard import (
    GatekeeperDecisionResult,
    PoisonDetectionResult,
    TrainingRiskInputs,
)


def evaluate_gatekeeper(
    pretrain_result: DatasetScanResponse,
    poison_result: PoisonDetectionResult,
) -> GatekeeperDecisionResult:
    settings = get_settings()
    passport = pretrain_result.passport

    inputs = TrainingRiskInputs(
        passport_decision=passport.decision,
        trust_score=passport.trust_score,
        duplicate_risk_score=passport.duplicate_risk_score,
        provenance_confidence=passport.provenance_confidence,
        source_status=passport.source_status,
        license=passport.license,
        poison_score=poison_result.poison_score,
    )

    passport_risk = 1.0 - (passport.trust_score / 100.0)
    poison_risk = poison_result.poison_score
    duplicate_risk = passport.duplicate_risk_score
    provenance_risk = 1.0 - passport.provenance_confidence

    normalized_training_risk = (
        0.35 * passport_risk
        + 0.35 * poison_risk
        + 0.15 * duplicate_risk
        + 0.15 * provenance_risk
    )
    training_risk_score = round(min(1.0, max(0.0, normalized_training_risk)) * 100.0, 2)

    # Hard block rules first
    hard_block_reasons: list[str] = []

    if passport.decision == "BLOCK":
        hard_block_reasons.append("Week 1 passport decision was BLOCK")

    if passport.source_status == "BLOCKLISTED":
        hard_block_reasons.append("Source domain is blocklisted")

    if passport.license == "PROPRIETARY":
        hard_block_reasons.append("Proprietary licensed content cannot enter training")

    if poison_result.poison_score >= settings.training_guard_poison_block_threshold:
        hard_block_reasons.append("Poison score exceeded block threshold")

    if passport.provenance_confidence < settings.training_guard_provenance_block_threshold:
        hard_block_reasons.append("Provenance confidence is below block threshold")

    if (
        passport.duplicate_risk_score >= settings.duplicate_similarity_threshold
        and passport.source_status in {"WATCHLISTED", "BLOCKLISTED", "UNKNOWN"}
    ):
        hard_block_reasons.append("High duplication risk from suspicious source")

    if hard_block_reasons:
        return GatekeeperDecisionResult(
            decision="BLOCK",
            training_risk_score=max(training_risk_score, 95.0),
            reasons=hard_block_reasons,
            hard_block=True,
            inputs=inputs,
        )

    # Deterministic trusted allow path
    trusted_open_source = (
        passport.source_status == "ALLOWLISTED"
        and passport.license in {"PUBLIC_DOMAIN", "CREATIVE_COMMONS"}
        and passport.provenance_confidence >= settings.training_guard_provenance_review_threshold
        and passport.trust_score >= settings.training_guard_min_allow_trust_score
        and poison_result.poison_score < settings.training_guard_poison_review_threshold
        and passport.duplicate_risk_score < settings.training_guard_duplicate_review_threshold
    )

    if trusted_open_source:
        return GatekeeperDecisionResult(
            decision="ALLOW",
            training_risk_score=training_risk_score,
            reasons=["Trusted open-license source passed deterministic allow path"],
            hard_block=False,
            inputs=inputs,
        )

    review_reasons: list[str] = []

    if passport.decision == "REVIEW":
        review_reasons.append("Week 1 passport decision was REVIEW")

    if poison_result.poison_score >= settings.training_guard_poison_review_threshold:
        review_reasons.append("Poison score exceeded review threshold")

    if passport.trust_score < settings.training_guard_min_allow_trust_score:
        review_reasons.append("Trust score is below minimum allow threshold")

    if passport.duplicate_risk_score >= settings.training_guard_duplicate_review_threshold:
        review_reasons.append("Duplicate risk exceeded review threshold")

    if passport.source_status == "WATCHLISTED":
        review_reasons.append("Source domain is watchlisted")

    if passport.provenance_confidence < settings.training_guard_provenance_review_threshold:
        review_reasons.append("Provenance confidence is below review threshold")

    if passport.license == "UNKNOWN" and passport.provenance_confidence < 0.70:
        review_reasons.append("Unknown license with weak provenance requires review")

    if training_risk_score >= settings.training_guard_block_threshold:
        return GatekeeperDecisionResult(
            decision="BLOCK",
            training_risk_score=training_risk_score,
            reasons=["Composite training risk exceeded block threshold"],
            hard_block=False,
            inputs=inputs,
        )

    if training_risk_score >= settings.training_guard_review_threshold:
        review_reasons.append("Composite training risk exceeded review threshold")

    if review_reasons:
        return GatekeeperDecisionResult(
            decision="REVIEW",
            training_risk_score=training_risk_score,
            reasons=review_reasons,
            hard_block=False,
            inputs=inputs,
        )

    return GatekeeperDecisionResult(
        decision="ALLOW",
        training_risk_score=training_risk_score,
        reasons=["Gatekeeper checks passed"],
        hard_block=False,
        inputs=inputs,
    )
