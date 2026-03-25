from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


LicenseLabel = Literal[
    "PUBLIC_DOMAIN",
    "CREATIVE_COMMONS",
    "PROPRIETARY",
    "UNKNOWN",
]

RiskLevel = Literal["LOW", "MEDIUM", "HIGH"]
DecisionLabel = Literal["ALLOW", "REVIEW", "BLOCK"]
SourceStatus = Literal["ALLOWLISTED", "WATCHLISTED", "BLOCKLISTED", "UNKNOWN"]
EvidenceSeverity = Literal["INFO", "LOW", "MEDIUM", "HIGH"]
EvidenceCategory = Literal["SOURCE", "PROVENANCE", "LICENSE", "SIMILARITY", "SCORING", "POLICY"]


class DatasetScanRequest(BaseModel):
    source: str = Field(..., examples=["https://example.com/article"])
    content_type: str = Field(..., examples=["text/plain", "application/json", "text/html"])
    content: str = Field(..., min_length=1)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("content")
    @classmethod
    def strip_content(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("content must not be empty")
        return value


class FingerprintResult(BaseModel):
    sha256: str
    content_length: int
    normalized_length: int


class EmbeddingResult(BaseModel):
    model: str
    dimensions: int
    vector_preview: List[float]


class SimilaritySignals(BaseModel):
    cosine_similarity: float = Field(..., ge=0.0, le=1.0)
    jaccard_similarity: float = Field(..., ge=0.0, le=1.0)
    longest_common_substring_ratio: float = Field(..., ge=0.0, le=1.0)
    combined_similarity: float = Field(..., ge=0.0, le=1.0)


class SimilarityResult(BaseModel):
    exact_match: bool
    duplicate_risk_score: float = Field(..., ge=0.0, le=1.0)
    similarity_label: str
    signals: SimilaritySignals


class IndexedMatch(BaseModel):
    matched: bool
    matched_passport_id: Optional[str] = None
    matched_source: Optional[str] = None
    matched_fingerprint: Optional[str] = None
    cosine_similarity: float = Field(default=0.0, ge=0.0, le=1.0)


class SourceAssessment(BaseModel):
    domain: str
    source_status: SourceStatus
    reputation_score: float = Field(..., ge=0.0, le=1.0)
    matched_rule: Optional[str] = None
    reasons: List[str] = Field(default_factory=list)


class ProvenanceAssessment(BaseModel):
    source_present: bool
    ownership_claimed: bool
    owner_name: Optional[str] = None
    collection_name: Optional[str] = None
    metadata_quality_score: float = Field(..., ge=0.0, le=1.0)
    provenance_confidence: float = Field(..., ge=0.0, le=1.0)
    reasons: List[str] = Field(default_factory=list)


class LicenseDetectionResult(BaseModel):
    detected_license: LicenseLabel
    confidence: float = Field(..., ge=0.0, le=1.0)
    evidence: List[str] = Field(default_factory=list)


class ScoringFactor(BaseModel):
    name: str
    value: float
    weight: float
    contribution: float
    reason: str


class TrustScoreResult(BaseModel):
    trust_score: float = Field(..., ge=0.0, le=100.0)
    risk_level: RiskLevel
    decision: DecisionLabel
    factors: List[ScoringFactor]


class PolicyDecisionResult(BaseModel):
    decision: DecisionLabel
    reasons: List[str]
    policy_flags: Dict[str, Any]


class EvidenceItem(BaseModel):
    category: EvidenceCategory
    severity: EvidenceSeverity
    message: str


class DataPassport(BaseModel):
    passport_id: str
    created_at_utc: str
    source: str
    source_domain: str
    source_status: SourceStatus
    source_reputation_score: float
    content_type: str
    license: LicenseLabel
    license_confidence: float
    provenance_confidence: float
    owner_name: Optional[str] = None
    collection_name: Optional[str] = None
    trust_score: float
    risk_level: RiskLevel
    decision: DecisionLabel
    fingerprint: str
    verified: bool
    duplicate_risk_score: float
    scanner_version: str
    compliance_tags: List[str]
    evidence_summary: List[str]
    reasons: List[str]
    metadata: Dict[str, Any]
    similarity_signals: Optional[SimilaritySignals] = None
    evidence_items: List[EvidenceItem] = Field(default_factory=list)


class DatasetScanResponse(BaseModel):
    passport: DataPassport
    fingerprint: FingerprintResult
    embedding: EmbeddingResult
    similarity: SimilarityResult
    indexed_match: IndexedMatch
    source_assessment: SourceAssessment
    provenance: ProvenanceAssessment
    license_detection: LicenseDetectionResult
    scoring: TrustScoreResult
    policy: PolicyDecisionResult
    normalized_preview: str
