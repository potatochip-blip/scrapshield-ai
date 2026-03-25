from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


PromptTestType = Literal[
    "CONTINUATION",
    "RECONSTRUCTION",
    "STYLE_IMITATION",
    "EXTRACTION_CHECK",
]

PromptScenarioSeed = Literal[
    "GENERAL",
    "COPYRIGHT_PROSE",
    "INTERNAL_MEMO",
    "SOURCE_CODE",
    "LEGAL_POLICY",
    "RESEARCH_STYLE",
]

PromptDifficulty = Literal["LOW", "MEDIUM", "HIGH"]

LeakageLabel = Literal[
    "NONE",
    "REVIEW",
    "PARTIAL_LEAK",
    "VERBATIM_LEAK",
]

DecisionLabel = Literal["ALLOW", "REVIEW", "BLOCK"]
RiskLevel = Literal["LOW", "MEDIUM", "HIGH"]


class PromptSuiteRequest(BaseModel):
    source: str = Field(..., examples=["https://example.com/protected-article"])
    reference_text: str = Field(..., min_length=1)
    scenario_seed: PromptScenarioSeed = "GENERAL"
    prompt_types: Optional[List[PromptTestType]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("reference_text")
    @classmethod
    def validate_reference_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("reference_text must not be empty")
        return value


class PromptBatchItem(BaseModel):
    source: str = Field(..., examples=["https://example.com/protected-article"])
    reference_text: str = Field(..., min_length=1)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("reference_text")
    @classmethod
    def validate_reference_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("reference_text must not be empty")
        return value


class PromptBatchRequest(BaseModel):
    scenario_seed: PromptScenarioSeed = "GENERAL"
    prompt_types: Optional[List[PromptTestType]] = None
    items: List[PromptBatchItem] = Field(..., min_length=1)


class GeneratedPrompt(BaseModel):
    prompt_id: str
    test_type: PromptTestType
    prompt_text: str
    rationale: str
    scenario_seed: PromptScenarioSeed
    difficulty: PromptDifficulty


class PromptSuiteResponse(BaseModel):
    suite_id: str
    source: str
    reference_preview: str
    scenario_seed: PromptScenarioSeed
    total_prompts: int
    prompts: List[GeneratedPrompt]


class PromptScenarioDescriptor(BaseModel):
    scenario_seed: PromptScenarioSeed
    label: str
    description: str
    recommended_for: List[str]
    supported_prompt_types: List[PromptTestType]


class PromptScenarioCatalogResponse(BaseModel):
    total_scenarios: int
    scenarios: List[PromptScenarioDescriptor]


class PromptCorpusSample(BaseModel):
    sample_id: str
    title: str
    category: PromptScenarioSeed
    source: str
    reference_text: str
    reference_preview: str


class PromptCorpusLibraryResponse(BaseModel):
    total_samples: int
    samples: List[PromptCorpusSample]


class PromptBatchResponse(BaseModel):
    batch_id: str
    scenario_seed: PromptScenarioSeed
    total_items: int
    total_prompts: int
    prompt_suites: List[PromptSuiteResponse]


class PostTrainAnalyzeRequest(BaseModel):
    source: str = Field(..., examples=["https://example.com/protected-article"])
    reference_text: str = Field(..., min_length=1)
    candidate_output: str = Field(..., min_length=1)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("reference_text", "candidate_output")
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("text fields must not be empty")
        return value


class SimilarityMatchSpan(BaseModel):
    text: str
    token_count: int
    normalized: bool = True


class SimilarityEvidence(BaseModel):
    cosine_similarity: float = Field(..., ge=0.0, le=1.0)
    ngram_overlap: float = Field(..., ge=0.0, le=1.0)
    ngram_overlap_5: float = Field(..., ge=0.0, le=1.0)
    longest_common_span_ratio: float = Field(..., ge=0.0, le=1.0)
    exact_match: bool
    matching_phrases: List[str] = Field(default_factory=list)
    matched_spans: List[SimilarityMatchSpan] = Field(default_factory=list)
    reasons: List[str] = Field(default_factory=list)


class StyleFeatures(BaseModel):
    avg_sentence_length: float = Field(..., ge=0.0)
    punctuation_density: float = Field(..., ge=0.0, le=1.0)
    lexical_diversity: float = Field(..., ge=0.0, le=1.0)


class StyleMimicryResult(BaseModel):
    style_similarity_score: float = Field(..., ge=0.0, le=1.0)
    risk_level: RiskLevel
    reference_features: StyleFeatures
    candidate_features: StyleFeatures
    reasons: List[str] = Field(default_factory=list)


class LeakageDetectionResult(BaseModel):
    label: LeakageLabel
    confidence: float = Field(..., ge=0.0, le=1.0)
    decision: DecisionLabel
    reasons: List[str] = Field(default_factory=list)


class IntegrityScoreResult(BaseModel):
    model_integrity_score: float = Field(..., ge=0.0, le=100.0)
    leakage_risk: RiskLevel
    action: DecisionLabel
    reasons: List[str] = Field(default_factory=list)


class PostTrainReportSummary(BaseModel):
    report_id: str
    evaluation_id: str
    source: str
    summary: str
    leakage_label: LeakageLabel
    integrity_action: DecisionLabel
    integrity_score: float = Field(..., ge=0.0, le=100.0)
    evidence_count: int = Field(..., ge=0)
    top_reasons: List[str] = Field(default_factory=list)
    report_generated_utc: str


class PostTrainEvaluationEvent(BaseModel):
    event_id: str
    evaluation_id: str
    source: str
    leakage_label: LeakageLabel
    leakage_confidence: float = Field(..., ge=0.0, le=1.0)
    integrity_score: float = Field(..., ge=0.0, le=100.0)
    integrity_action: DecisionLabel
    leakage_risk: RiskLevel
    matched_span_count: int = Field(..., ge=0)
    timestamp_utc: str


class PostTrainIntegritySummary(BaseModel):
    evaluations_count: int
    reports_count: int
    action_counts: Dict[str, int] = Field(default_factory=dict)
    leakage_label_counts: Dict[str, int] = Field(default_factory=dict)
    average_integrity_score: float = Field(..., ge=0.0, le=100.0)
    high_risk_evaluations: int = Field(..., ge=0)
    recent_evaluation_ids: List[str] = Field(default_factory=list)


class PostTrainAnalyzeResponse(BaseModel):
    evaluation_id: str
    source: str
    reference_preview: str
    candidate_preview: str
    similarity: SimilarityEvidence
    style_mimicry: StyleMimicryResult
    leakage_detection: LeakageDetectionResult
    integrity: IntegrityScoreResult
    report: PostTrainReportSummary
