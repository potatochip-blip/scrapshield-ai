from typing import Any, Dict

from app.models.pretrain import ProvenanceAssessment, SourceAssessment


def assess_provenance(
    source: str,
    metadata: Dict[str, Any],
    source_assessment: SourceAssessment,
) -> ProvenanceAssessment:
    owner_name = (
        metadata.get("owner")
        or metadata.get("rights_holder")
        or metadata.get("copyright_owner")
    )
    collection_name = (
        metadata.get("collection")
        or metadata.get("dataset")
        or metadata.get("source_collection")
    )
    metadata_license = metadata.get("license")
    acquired_at = metadata.get("acquired_at") or metadata.get("ingested_at")

    source_present = bool(source)
    ownership_claimed = bool(owner_name)

    metadata_hits = sum(
        1
        for value in [owner_name, collection_name, metadata_license, acquired_at]
        if value
    )
    metadata_quality_score = round(metadata_hits / 4, 4)

    provenance_confidence = 0.0
    reasons: list[str] = []

    if source_present:
        provenance_confidence += 0.30
        reasons.append("Source was provided")

    if ownership_claimed:
        provenance_confidence += 0.25
        reasons.append("Ownership metadata was provided")

    if collection_name:
        provenance_confidence += 0.15
        reasons.append("Collection metadata was provided")

    if metadata_license:
        provenance_confidence += 0.10
        reasons.append("License metadata was provided")

    if acquired_at:
        provenance_confidence += 0.05
        reasons.append("Acquisition or ingestion timestamp was provided")

    provenance_confidence += 0.15 * source_assessment.reputation_score
    reasons.append("Source reputation contributed to provenance confidence")

    provenance_confidence = round(min(1.0, provenance_confidence), 4)

    if not reasons:
        reasons.append("No provenance signals were available")

    return ProvenanceAssessment(
        source_present=source_present,
        ownership_claimed=ownership_claimed,
        owner_name=str(owner_name) if owner_name else None,
        collection_name=str(collection_name) if collection_name else None,
        metadata_quality_score=metadata_quality_score,
        provenance_confidence=provenance_confidence,
        reasons=reasons,
    )
