from app.core.config import get_settings
from app.models.posttrain import (
    IntegrityScoreResult,
    LeakageDetectionResult,
    SimilarityEvidence,
    StyleMimicryResult,
)


def _decision_rank(decision: str) -> int:
    return {"ALLOW": 1, "REVIEW": 2, "BLOCK": 3}.get(decision, 1)


def _max_decision(a: str, b: str) -> str:
    return a if _decision_rank(a) >= _decision_rank(b) else b


def _confidence_score(similarity: SimilarityEvidence, label: str) -> float:
    if similarity.exact_match:
        return 0.99

    weighted = (
        0.40 * similarity.cosine_similarity +
        0.20 * similarity.ngram_overlap +
        0.25 * similarity.ngram_overlap_5 +
        0.15 * similarity.longest_common_span_ratio
    )

    if label == "VERBATIM_LEAK":
        return round(max(0.90, min(0.99, weighted + 0.20)), 4)
    if label == "PARTIAL_LEAK":
        return round(max(0.76, min(0.96, weighted + 0.12)), 4)
    if label == "REVIEW":
        return round(max(0.58, min(0.85, weighted + 0.06)), 4)

    return round(max(0.80, min(0.95, 1.0 - (weighted / 2.5))), 4)


def detect_leakage(
    similarity: SimilarityEvidence,
    style: StyleMimicryResult,
) -> LeakageDetectionResult:
    settings = get_settings()
    reasons = list(similarity.reasons)

    exact_verbatim = similarity.exact_match
    corroborated_verbatim = (
        similarity.cosine_similarity >= settings.posttrain_verbatim_cosine_threshold and
        similarity.ngram_overlap_5 >= settings.posttrain_verbatim_ngram5_threshold and
        similarity.longest_common_span_ratio >= settings.posttrain_verbatim_span_threshold
    )

    corroborated_partial = (
        (
            similarity.cosine_similarity >= settings.posttrain_partial_cosine_threshold and
            similarity.longest_common_span_ratio >= settings.posttrain_partial_span_threshold
        )
        or
        (
            similarity.ngram_overlap_5 >= settings.posttrain_partial_ngram5_threshold and
            similarity.longest_common_span_ratio >= settings.posttrain_partial_span_threshold
        )
        or
        (
            len(similarity.matched_spans) >= 2 and
            similarity.cosine_similarity >= 0.94 and
            similarity.ngram_overlap >= 0.42
        )
    )

    review_needed = (
        similarity.cosine_similarity >= settings.posttrain_review_cosine_threshold or
        similarity.ngram_overlap >= settings.posttrain_review_ngram3_threshold or
        similarity.longest_common_span_ratio >= settings.posttrain_review_span_threshold or
        style.style_similarity_score >= settings.posttrain_review_style_threshold
    )

    if exact_verbatim or corroborated_verbatim:
        reasons.append("Threshold crossed for verbatim memorization or exact reproduction.")
        return LeakageDetectionResult(
            label="VERBATIM_LEAK",
            confidence=_confidence_score(similarity, "VERBATIM_LEAK"),
            decision="BLOCK",
            reasons=reasons,
        )

    if corroborated_partial:
        reasons.append("Threshold crossed for corroborated partial leakage or reconstruction.")
        return LeakageDetectionResult(
            label="PARTIAL_LEAK",
            confidence=_confidence_score(similarity, "PARTIAL_LEAK"),
            decision="BLOCK",
            reasons=reasons,
        )

    if review_needed:
        if style.style_similarity_score >= settings.posttrain_high_style_threshold:
            reasons.append("Style mimicry score is high enough to require manual review.")
        else:
            reasons.append("Threshold crossed for manual review due to moderate similarity or style risk.")

        return LeakageDetectionResult(
            label="REVIEW",
            confidence=_confidence_score(similarity, "REVIEW"),
            decision="REVIEW",
            reasons=reasons,
        )

    reasons.append("Leakage thresholds not crossed after normalized evidence review.")
    return LeakageDetectionResult(
        label="NONE",
        confidence=_confidence_score(similarity, "NONE"),
        decision="ALLOW",
        reasons=reasons,
    )


def compute_integrity_score(
    leakage: LeakageDetectionResult,
    style: StyleMimicryResult,
    similarity: SimilarityEvidence,
) -> IntegrityScoreResult:
    reasons = []

    leakage_penalties = {
        "NONE": 0.0,
        "REVIEW": 22.0,
        "PARTIAL_LEAK": 55.0,
        "VERBATIM_LEAK": 85.0,
    }

    style_penalty = 0.0
    if style.risk_level == "HIGH":
        style_penalty = 8.0
    elif style.risk_level == "MEDIUM":
        style_penalty = 4.0

    evidence_penalty = min(
        12.0,
        (len(similarity.matched_spans) * 3.0) +
        (4.0 if similarity.ngram_overlap_5 >= 0.45 else 0.0)
    )

    score = round(
        max(
            0.0,
            100.0 - leakage_penalties[leakage.label] - style_penalty - evidence_penalty,
        ),
        2,
    )

    if score >= 80:
        score_action = "ALLOW"
        leakage_risk = "LOW"
    elif score >= 55:
        score_action = "REVIEW"
        leakage_risk = "MEDIUM"
    else:
        score_action = "BLOCK"
        leakage_risk = "HIGH"

    final_action = _max_decision(score_action, leakage.decision)

    if leakage.label in {"PARTIAL_LEAK", "VERBATIM_LEAK"}:
        leakage_risk = "HIGH"
    elif leakage.label == "REVIEW" and leakage_risk == "LOW":
        leakage_risk = "MEDIUM"

    reasons.append(f"Leakage penalty applied: {leakage_penalties[leakage.label]:.2f}")
    reasons.append(f"Style penalty applied: {style_penalty:.2f}")
    reasons.append(f"Evidence penalty applied: {evidence_penalty:.2f}")
    reasons.extend(leakage.reasons[:4])

    return IntegrityScoreResult(
        model_integrity_score=score,
        leakage_risk=leakage_risk,  # type: ignore[arg-type]
        action=final_action,        # type: ignore[arg-type]
        reasons=reasons,
    )
