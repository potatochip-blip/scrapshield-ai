from app.models.pretrain import ScoringFactor, TrustScoreResult


LICENSE_BASE_SCORES = {
    "PUBLIC_DOMAIN": 0.95,
    "CREATIVE_COMMONS": 0.85,
    "PROPRIETARY": 0.20,
    "UNKNOWN": 0.40,
}


def compute_trust_score(
    source: str,
    detected_license: str,
    license_confidence: float,
    duplicate_risk_score: float,
    provenance_confidence: float,
    source_reputation_score: float,
) -> TrustScoreResult:
    license_base = LICENSE_BASE_SCORES.get(detected_license, 0.40)
    license_score = min(1.0, max(0.0, (license_base + license_confidence) / 2))
    originality_score = max(0.0, 1.0 - duplicate_risk_score)
    domain_score = source_reputation_score
    provenance_score = provenance_confidence

    weights = {
        "license_score": 0.35,
        "originality_score": 0.25,
        "domain_score": 0.20,
        "provenance_score": 0.20,
    }

    factor_rows = [
        (
            "license_score",
            license_score,
            weights["license_score"],
            f"Derived from detected license='{detected_license}' and confidence={license_confidence:.2f}",
        ),
        (
            "originality_score",
            originality_score,
            weights["originality_score"],
            f"Computed from duplicate_risk_score={duplicate_risk_score:.2f}",
        ),
        (
            "domain_score",
            domain_score,
            weights["domain_score"],
            f"Derived from source reputation={source_reputation_score:.2f}",
        ),
        (
            "provenance_score",
            provenance_score,
            weights["provenance_score"],
            f"Derived from provenance_confidence={provenance_confidence:.2f}",
        ),
    ]

    factors = []
    total = 0.0
    for name, value, weight, reason in factor_rows:
        contribution = value * weight
        total += contribution
        factors.append(
            ScoringFactor(
                name=name,
                value=round(value, 4),
                weight=weight,
                contribution=round(contribution, 4),
                reason=reason,
            )
        )

    trust_score = round(total * 100, 2)

    if trust_score >= 80:
        risk_level = "LOW"
        decision = "ALLOW"
    elif trust_score >= 55:
        risk_level = "MEDIUM"
        decision = "REVIEW"
    else:
        risk_level = "HIGH"
        decision = "BLOCK"

    return TrustScoreResult(
        trust_score=trust_score,
        risk_level=risk_level,
        decision=decision,
        factors=factors,
    )
