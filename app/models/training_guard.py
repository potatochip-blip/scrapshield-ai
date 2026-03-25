from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator

from app.models.pretrain import DataPassport


GuardDecision = Literal["ALLOW", "REVIEW", "BLOCK"]
PoisonRiskLevel = Literal["LOW", "MEDIUM", "HIGH"]
AlertSeverity = Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]


class TrainingGuardItemRequest(BaseModel):
    item_id: str = Field(..., examples=["item-001"])
    source: str = Field(..., examples=["https://example.com/data"])
    content_type: str = Field(..., examples=["text/plain"])
    content: str = Field(..., min_length=1)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("content")
    @classmethod
    def strip_content(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("content must not be empty")
        return value


class TrainingGuardEvaluateItemRequest(BaseModel):
    training_run_id: str = Field(..., examples=["TR-2026-0001"])
    model_name: str = Field(..., examples=["scrapshield-pretrain-v1"])
    item: TrainingGuardItemRequest


class TrainingGuardBatchRequest(BaseModel):
    training_run_id: str = Field(..., examples=["TR-2026-0001"])
    model_name: str = Field(..., examples=["scrapshield-pretrain-v1"])
    items: List[TrainingGuardItemRequest] = Field(..., min_length=1)


class PoisonSignals(BaseModel):
    repeated_token_ratio: float = Field(default=0.0, ge=0.0, le=1.0)
    top_token_concentration: float = Field(default=0.0, ge=0.0, le=1.0)
    char_entropy: float = Field(default=0.0, ge=0.0)
    trigger_hits: List[str] = Field(default_factory=list)
    long_repeat_score: float = Field(default=0.0, ge=0.0, le=1.0)
    base64_like_ratio: float = Field(default=0.0, ge=0.0, le=1.0)
    control_char_ratio: float = Field(default=0.0, ge=0.0, le=1.0)


class PoisonDetectionResult(BaseModel):
    poison_score: float = Field(..., ge=0.0, le=1.0)
    risk_level: PoisonRiskLevel
    signals: PoisonSignals
    reasons: List[str] = Field(default_factory=list)


class TrainingRiskInputs(BaseModel):
    passport_decision: GuardDecision
    trust_score: float = Field(..., ge=0.0, le=100.0)
    duplicate_risk_score: float = Field(..., ge=0.0, le=1.0)
    provenance_confidence: float = Field(..., ge=0.0, le=1.0)
    source_status: str
    license: str
    poison_score: float = Field(..., ge=0.0, le=1.0)


class GatekeeperDecisionResult(BaseModel):
    decision: GuardDecision
    training_risk_score: float = Field(..., ge=0.0, le=100.0)
    reasons: List[str] = Field(default_factory=list)
    hard_block: bool
    inputs: TrainingRiskInputs


class TrainingGuardAlert(BaseModel):
    alert_id: str
    alert_code: str
    severity: AlertSeverity
    action: GuardDecision
    message: str
    item_id: str
    training_run_id: str
    timestamp_utc: str


class TrainingGuardItemResult(BaseModel):
    training_run_id: str
    model_name: str
    item_id: str
    passport: DataPassport
    poison: PoisonDetectionResult
    gatekeeper: GatekeeperDecisionResult
    alerts: List[TrainingGuardAlert] = Field(default_factory=list)


class TrainingGuardBatchSummary(BaseModel):
    total_items: int
    allow_count: int
    review_count: int
    block_count: int


class RepeatedConcentrationRecord(BaseModel):
    key: str
    count: int
    item_ids: List[str] = Field(default_factory=list)


class TrainingGuardBatchInsights(BaseModel):
    repeated_domains: List[RepeatedConcentrationRecord] = Field(default_factory=list)
    repeated_sources: List[RepeatedConcentrationRecord] = Field(default_factory=list)
    repeated_fingerprints: List[RepeatedConcentrationRecord] = Field(default_factory=list)
    highest_severity: AlertSeverity = "LOW"


class TrainingGuardBatchResponse(BaseModel):
    training_run_id: str
    model_name: str
    overall_decision: GuardDecision
    overall_risk_score: float = Field(..., ge=0.0, le=100.0)
    summary: TrainingGuardBatchSummary
    alerts: List[TrainingGuardAlert] = Field(default_factory=list)
    insights: TrainingGuardBatchInsights
    items: List[TrainingGuardItemResult]


class TrainingGuardStatsResponse(BaseModel):
    alerts_count: int
    events_count: int
    alert_severity_counts: Dict[str, int] = Field(default_factory=dict)
    decision_counts: Dict[str, int] = Field(default_factory=dict)
    recent_training_run_ids: List[str] = Field(default_factory=list)
