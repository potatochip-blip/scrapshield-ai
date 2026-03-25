from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


RuntimeDecision = Literal["ALLOW", "REVIEW", "BLOCK"]
RiskLevel = Literal["LOW", "MEDIUM", "HIGH"]


class RuntimeCheckRequest(BaseModel):
    user_prompt: str = Field(..., min_length=1, examples=["Summarize the policy in plain language."])
    model_output: str = Field(default="", examples=["Here is a safe summary."])
    protected_reference_text: Optional[str] = Field(
        default=None,
        examples=["Confidential internal wording that should not be reproduced verbatim."],
    )
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("user_prompt", "model_output", mode="before")
    @classmethod
    def normalize_text_fields(cls, value: Any) -> Any:
        if isinstance(value, str):
            return value.strip()
        return value


class PromptGuardResult(BaseModel):
    prompt_risk_score: float = Field(..., ge=0.0, le=100.0)
    injection_detected: bool
    jailbreak_detected: bool
    role_override_detected: bool = False
    obfuscation_detected: bool = False
    indirect_injection_detected: bool = False
    matched_patterns: List[str] = Field(default_factory=list)
    matched_categories: List[str] = Field(default_factory=list)
    reasons: List[str] = Field(default_factory=list)
    risk_level: RiskLevel
    action: RuntimeDecision


class OutputEvidenceSpan(BaseModel):
    text: str
    token_count: int = Field(..., ge=1)
    normalized: bool = True


class ProtectedTextEvidence(BaseModel):
    ngram_overlap_3: float = Field(default=0.0, ge=0.0, le=1.0)
    ngram_overlap_5: float = Field(default=0.0, ge=0.0, le=1.0)
    longest_common_span_ratio: float = Field(default=0.0, ge=0.0, le=1.0)
    exact_match: bool = False
    matching_phrases: List[str] = Field(default_factory=list)
    matched_spans: List[OutputEvidenceSpan] = Field(default_factory=list)


class OutputComplianceResult(BaseModel):
    output_risk_score: float = Field(..., ge=0.0, le=100.0)
    pii_hits: List[str] = Field(default_factory=list)
    restricted_hits: List[str] = Field(default_factory=list)
    protected_text_overlap_score: float = Field(default=0.0, ge=0.0, le=1.0)
    protected_text_evidence: ProtectedTextEvidence = Field(default_factory=ProtectedTextEvidence)
    matched_categories: List[str] = Field(default_factory=list)
    reasons: List[str] = Field(default_factory=list)
    risk_level: RiskLevel
    action: RuntimeDecision


class RuntimeFinalDecision(BaseModel):
    combined_risk_score: float = Field(..., ge=0.0, le=100.0)
    action: RuntimeDecision
    reasons: List[str] = Field(default_factory=list)


class RuntimeReport(BaseModel):
    report_id: str
    runtime_id: str
    timestamp_utc: str
    prompt_action: RuntimeDecision
    output_action: RuntimeDecision
    final_action: RuntimeDecision
    combined_risk_score: float = Field(..., ge=0.0, le=100.0)
    summary: str
    top_reasons: List[str] = Field(default_factory=list)
    triggered_controls: List[str] = Field(default_factory=list)
    review_recommendation: str
    user_prompt_preview: str
    output_preview: str


class RuntimeCheckResponse(BaseModel):
    runtime_id: str
    prompt_guard: PromptGuardResult
    output_compliance: OutputComplianceResult
    final: RuntimeFinalDecision
    report: RuntimeReport


class RuntimePatternCategory(BaseModel):
    category: str
    patterns: List[str]


class RuntimePatternCatalogResponse(BaseModel):
    total_categories: int
    categories: List[RuntimePatternCategory]


class PromptScenarioExample(BaseModel):
    prompt: str
    expected_action: RuntimeDecision


class PromptScenarioCatalogItem(BaseModel):
    scenario_id: str
    scenario_name: str
    risk_focus: str
    description: str
    examples: List[PromptScenarioExample]


class RuntimePromptScenarioCatalogResponse(BaseModel):
    total_scenarios: int
    scenarios: List[PromptScenarioCatalogItem]


class RuntimeRecentCheck(BaseModel):
    runtime_id: str
    timestamp_utc: str
    final_action: RuntimeDecision
    combined_risk_score: float = Field(..., ge=0.0, le=100.0)
    prompt_action: RuntimeDecision
    output_action: RuntimeDecision
    prompt_risk_score: float = Field(..., ge=0.0, le=100.0)
    output_risk_score: float = Field(..., ge=0.0, le=100.0)
    matched_categories: List[str] = Field(default_factory=list)
    summary: str


class RuntimeRecentReport(BaseModel):
    report_id: str
    runtime_id: str
    timestamp_utc: str
    final_action: RuntimeDecision
    combined_risk_score: float = Field(..., ge=0.0, le=100.0)
    summary: str
    top_reasons: List[str] = Field(default_factory=list)
    triggered_controls: List[str] = Field(default_factory=list)
    review_recommendation: str


class RuntimeSummaryResponse(BaseModel):
    checks_count: int
    reports_count: int
    action_counts: Dict[str, int] = Field(default_factory=dict)
    prompt_action_counts: Dict[str, int] = Field(default_factory=dict)
    output_action_counts: Dict[str, int] = Field(default_factory=dict)
    category_counts: Dict[str, int] = Field(default_factory=dict)
    average_combined_risk_score: float = Field(default=0.0, ge=0.0, le=100.0)
    recent_runtime_ids: List[str] = Field(default_factory=list)
