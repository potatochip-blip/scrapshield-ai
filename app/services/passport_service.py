from datetime import datetime, timezone

from app.core.config import get_settings
from app.core.policy import evaluate_policy
from app.models.pretrain import (
    DataPassport,
    DatasetScanRequest,
    DatasetScanResponse,
    IndexedMatch,
    PolicyDecisionResult,
    SimilarityResult,
    SimilaritySignals,
)
from app.services.audit_logger import write_audit_event
from app.services.dataset_scanner import scan_dataset_payload
from app.services.domain_intelligence import assess_source
from app.services.embeddings import encode_text, embedding_result
from app.services.evidence import build_evidence_items
from app.services.fingerprint import fingerprint_text
from app.services.license_detector import detect_license
from app.services.passport_store import persist_passport
from app.services.provenance import assess_provenance
from app.services.scoring import compute_trust_score
from app.services.text_similarity import build_similarity_signals
from app.services.vector_store import find_best_match_record, persist_record
from app.utils.ids import generate_passport_id


def _build_similarity_label(score: float) -> str:
    settings = get_settings()
    if score >= settings.duplicate_similarity_threshold:
        return "HIGH_DUPLICATION_RISK"
    if score >= settings.review_similarity_threshold:
        return "REVIEW_DUPLICATION_RISK"
    return "LOW_DUPLICATION_RISK"


def _build_compliance_tags(
    license_label: str,
    source_status: str,
    duplicate_risk_score: float,
    provenance_confidence: float,
    final_decision: str,
    exact_match: bool,
    signals: SimilaritySignals,
) -> list[str]:
    settings = get_settings()
    tags: list[str] = []

    if license_label in {"PUBLIC_DOMAIN", "CREATIVE_COMMONS"}:
        tags.append("OPEN_LICENSE")

    if source_status == "ALLOWLISTED":
        tags.append("TRUSTED_SOURCE")

    if source_status == "WATCHLISTED":
        tags.append("WATCHLIST_SOURCE")

    if source_status == "BLOCKLISTED":
        tags.append("BLOCKLIST_SOURCE")

    if duplicate_risk_score >= settings.review_similarity_threshold:
        tags.append("NEAR_DUPLICATE")

    if exact_match:
        tags.append("EXACT_DUPLICATE")

    if signals.jaccard_similarity >= 0.70:
        tags.append("TEXT_OVERLAP")

    if provenance_confidence < settings.policy_min_provenance_confidence:
        tags.append("LOW_PROVENANCE")

    if final_decision == "BLOCK":
        tags.append("RESTRICTED")

    return list(dict.fromkeys(tags))


def build_passport_response(payload: DatasetScanRequest) -> DatasetScanResponse:
    settings = get_settings()

    scanned = scan_dataset_payload(payload)
    normalized_text = scanned["normalized_content"]

    fingerprint = fingerprint_text(
        original_text=scanned["original_content"],
        normalized_text=normalized_text,
    )

    vector = encode_text(normalized_text)
    embedding = embedding_result(vector)

    candidate_match = find_best_match_record(
        current_vector=vector,
        current_fingerprint=fingerprint.sha256,
    )

    if candidate_match.get("exact_match"):
        signals = SimilaritySignals(
            cosine_similarity=1.0,
            jaccard_similarity=1.0,
            longest_common_substring_ratio=1.0,
            combined_similarity=1.0,
        )
        exact_match = True
    else:
        signals = build_similarity_signals(
            cosine_similarity=float(candidate_match.get("cosine_similarity", 0.0)),
            current_text=normalized_text,
            matched_text=str(candidate_match.get("normalized_text", "") or ""),
        )
        exact_match = False

    similarity = SimilarityResult(
        exact_match=exact_match,
        duplicate_risk_score=signals.combined_similarity,
        similarity_label=_build_similarity_label(signals.combined_similarity),
        signals=signals,
    )

    indexed_match = IndexedMatch(
        matched=signals.combined_similarity >= settings.review_similarity_threshold,
        matched_passport_id=candidate_match.get("matched_passport_id"),
        matched_source=candidate_match.get("matched_source"),
        matched_fingerprint=candidate_match.get("matched_fingerprint"),
        cosine_similarity=signals.cosine_similarity,
    )

    source_assessment = assess_source(scanned["source"])
    provenance = assess_provenance(
        source=scanned["source"],
        metadata=scanned["metadata"],
        source_assessment=source_assessment,
    )

    license_detection = detect_license(
        source=scanned["source"],
        normalized_text=normalized_text,
        metadata=scanned["metadata"],
        source_assessment=source_assessment,
        provenance_confidence=provenance.provenance_confidence,
    )

    scoring = compute_trust_score(
        source=scanned["source"],
        detected_license=license_detection.detected_license,
        license_confidence=license_detection.confidence,
        duplicate_risk_score=similarity.duplicate_risk_score,
        provenance_confidence=provenance.provenance_confidence,
        source_reputation_score=source_assessment.reputation_score,
    )

    policy_decision = evaluate_policy(
        detected_license=license_detection.detected_license,
        duplicate_risk_score=similarity.duplicate_risk_score,
        trust_score=scoring.trust_score,
        source_status=source_assessment.source_status,
        provenance_confidence=provenance.provenance_confidence,
    )

    final_decision = policy_decision.decision

    if final_decision == "BLOCK":
        passport_risk_level = "HIGH"
    elif final_decision == "REVIEW" and scoring.risk_level == "LOW":
        passport_risk_level = "MEDIUM"
    else:
        passport_risk_level = scoring.risk_level

    evidence_items = build_evidence_items(
        source_assessment=source_assessment,
        provenance=provenance,
        license_detection=license_detection,
        similarity=similarity,
        scoring=scoring,
        policy_decision=policy_decision,
    )

    reasons = [item.message for item in evidence_items]

    compliance_tags = _build_compliance_tags(
        license_label=license_detection.detected_license,
        source_status=source_assessment.source_status,
        duplicate_risk_score=similarity.duplicate_risk_score,
        provenance_confidence=provenance.provenance_confidence,
        final_decision=final_decision,
        exact_match=exact_match,
        signals=signals,
    )

    passport = DataPassport(
        passport_id=generate_passport_id(),
        created_at_utc=datetime.now(timezone.utc).isoformat(),
        source=scanned["source"],
        source_domain=scanned["source_domain"],
        source_status=source_assessment.source_status,
        source_reputation_score=source_assessment.reputation_score,
        content_type=scanned["content_type"],
        license=license_detection.detected_license,
        license_confidence=license_detection.confidence,
        provenance_confidence=provenance.provenance_confidence,
        owner_name=provenance.owner_name,
        collection_name=provenance.collection_name,
        trust_score=scoring.trust_score,
        risk_level=passport_risk_level,
        decision=final_decision,
        fingerprint=fingerprint.sha256,
        verified=(
            license_detection.detected_license in {"PUBLIC_DOMAIN", "CREATIVE_COMMONS"}
            and provenance.provenance_confidence >= settings.policy_min_provenance_confidence
            and source_assessment.source_status != "BLOCKLISTED"
        ),
        duplicate_risk_score=similarity.duplicate_risk_score,
        scanner_version=settings.app_version,
        compliance_tags=compliance_tags,
        evidence_summary=reasons[:10],
        reasons=reasons,
        metadata=scanned["metadata"],
        similarity_signals=signals,
        evidence_items=evidence_items,
    )

    persist_record(
        passport_id=passport.passport_id,
        source=passport.source,
        fingerprint=passport.fingerprint,
        embedding=vector,
        metadata=passport.metadata,
        normalized_text=normalized_text,
    )

    persist_passport(passport)

    write_audit_event(
        event_type="pretrain_scan",
        payload={
            "passport_id": passport.passport_id,
            "source": passport.source,
            "source_status": passport.source_status,
            "license": passport.license,
            "trust_score": passport.trust_score,
            "decision": passport.decision,
            "duplicate_risk_score": passport.duplicate_risk_score,
            "provenance_confidence": passport.provenance_confidence,
            "similarity_signals": signals.model_dump(),
            "matched_passport_id": indexed_match.matched_passport_id,
        },
    )

    return DatasetScanResponse(
        passport=passport,
        fingerprint=fingerprint,
        embedding=embedding,
        similarity=similarity,
        indexed_match=indexed_match,
        source_assessment=source_assessment,
        provenance=provenance,
        license_detection=license_detection,
        scoring=scoring,
        policy=PolicyDecisionResult(
            decision=policy_decision.decision,
            reasons=policy_decision.reasons,
            policy_flags=policy_decision.policy_flags,
        ),
        normalized_preview=scanned["normalized_preview"],
    )
