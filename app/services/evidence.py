from app.core.policy import PolicyDecision
from app.models.pretrain import (
    EvidenceItem,
    LicenseDetectionResult,
    ProvenanceAssessment,
    SimilarityResult,
    SourceAssessment,
    TrustScoreResult,
)


def _source_severity(status: str) -> str:
    if status == "BLOCKLISTED":
        return "HIGH"
    if status == "WATCHLISTED":
        return "MEDIUM"
    if status == "ALLOWLISTED":
        return "LOW"
    return "INFO"


def _provenance_severity(confidence: float) -> str:
    if confidence < 0.40:
        return "HIGH"
    if confidence < 0.60:
        return "MEDIUM"
    return "LOW"


def _license_severity(label: str) -> str:
    if label == "PROPRIETARY":
        return "HIGH"
    if label == "UNKNOWN":
        return "MEDIUM"
    return "LOW"


def _similarity_severity(score: float) -> str:
    if score >= 0.92:
        return "HIGH"
    if score >= 0.80:
        return "MEDIUM"
    return "LOW"


def _scoring_severity(score: float) -> str:
    if score < 55:
        return "HIGH"
    if score < 80:
        return "MEDIUM"
    return "LOW"


def build_evidence_items(
    source_assessment: SourceAssessment,
    provenance: ProvenanceAssessment,
    license_detection: LicenseDetectionResult,
    similarity: SimilarityResult,
    scoring: TrustScoreResult,
    policy_decision: PolicyDecision,
) -> list[EvidenceItem]:
    items: list[EvidenceItem] = []

    for reason in source_assessment.reasons:
        items.append(
            EvidenceItem(
                category="SOURCE",
                severity=_source_severity(source_assessment.source_status),
                message=reason,
            )
        )

    items.append(
        EvidenceItem(
            category="PROVENANCE",
            severity=_provenance_severity(provenance.provenance_confidence),
            message=(
                f"Provenance confidence={provenance.provenance_confidence:.2f}; "
                f"metadata_quality={provenance.metadata_quality_score:.2f}"
            ),
        )
    )

    for reason in provenance.reasons[:3]:
        items.append(
            EvidenceItem(
                category="PROVENANCE",
                severity=_provenance_severity(provenance.provenance_confidence),
                message=reason,
            )
        )

    for evidence in license_detection.evidence[:3]:
        items.append(
            EvidenceItem(
                category="LICENSE",
                severity=_license_severity(license_detection.detected_license),
                message=evidence,
            )
        )

    items.append(
        EvidenceItem(
            category="SIMILARITY",
            severity=_similarity_severity(similarity.duplicate_risk_score),
            message=(
                f"Similarity signals: cosine={similarity.signals.cosine_similarity:.2f}, "
                f"jaccard={similarity.signals.jaccard_similarity:.2f}, "
                f"lcs={similarity.signals.longest_common_substring_ratio:.2f}, "
                f"combined={similarity.signals.combined_similarity:.2f}"
            ),
        )
    )

    items.append(
        EvidenceItem(
            category="SCORING",
            severity=_scoring_severity(scoring.trust_score),
            message=f"Trust score={scoring.trust_score:.2f}; risk_level={scoring.risk_level}",
        )
    )

    for reason in policy_decision.reasons:
        lowered = reason.lower()
        severity = "HIGH" if "block" in lowered else "MEDIUM" if "review" in lowered else "LOW"
        items.append(
            EvidenceItem(
                category="POLICY",
                severity=severity,
                message=reason,
            )
        )

    seen: set[tuple[str, str, str]] = set()
    deduped: list[EvidenceItem] = []
    for item in items:
        key = (item.category, item.severity, item.message)
        if key not in seen:
            seen.add(key)
            deduped.append(item)

    return deduped[:25]
