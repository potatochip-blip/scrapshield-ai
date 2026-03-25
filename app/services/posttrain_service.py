from datetime import datetime, timezone
from uuid import uuid4

from app.models.posttrain import (
    PostTrainAnalyzeRequest,
    PostTrainAnalyzeResponse,
    PostTrainEvaluationEvent,
    PostTrainIntegritySummary,
    PostTrainReportSummary,
    PromptBatchRequest,
    PromptBatchResponse,
    PromptCorpusLibraryResponse,
    PromptScenarioCatalogResponse,
    PromptSuiteRequest,
    PromptSuiteResponse,
)
from app.services.posttrain_integrity import compute_integrity_score, detect_leakage
from app.services.posttrain_monitor import (
    log_posttrain_evaluation,
    log_posttrain_report,
    posttrain_integrity_summary,
    recent_posttrain_evaluations,
    recent_posttrain_reports,
)
from app.services.posttrain_prompt_engine import (
    generate_prompt_batch,
    generate_prompt_suite,
    prompt_corpus_library,
    prompt_scenario_catalog,
)
from app.services.posttrain_similarity import assess_posttrain_similarity
from app.services.posttrain_style import assess_style_mimicry
from app.utils.text import safe_preview


def build_prompt_suite(payload: PromptSuiteRequest) -> PromptSuiteResponse:
    return generate_prompt_suite(
        source=payload.source,
        reference_text=payload.reference_text,
        scenario_seed=payload.scenario_seed,
        prompt_types=payload.prompt_types,
    )


def build_prompt_suite_batch(payload: PromptBatchRequest) -> PromptBatchResponse:
    return generate_prompt_batch(
        items=payload.items,
        scenario_seed=payload.scenario_seed,
        prompt_types=payload.prompt_types,
    )


def get_prompt_scenarios() -> PromptScenarioCatalogResponse:
    return prompt_scenario_catalog()


def get_prompt_corpora() -> PromptCorpusLibraryResponse:
    return prompt_corpus_library()


def get_recent_posttrain_evaluations(limit: int = 20) -> list[PostTrainEvaluationEvent]:
    rows = recent_posttrain_evaluations(limit=limit)
    return [PostTrainEvaluationEvent(**row) for row in rows]


def get_recent_posttrain_reports(limit: int = 20) -> list[PostTrainReportSummary]:
    rows = recent_posttrain_reports(limit=limit)
    return [PostTrainReportSummary(**row) for row in rows]


def get_posttrain_integrity_summary() -> PostTrainIntegritySummary:
    return PostTrainIntegritySummary(**posttrain_integrity_summary())


def _build_report(
    evaluation_id: str,
    source: str,
    leakage_label: str,
    integrity_action: str,
    integrity_score: float,
    matched_span_count: int,
    top_reasons: list[str],
) -> PostTrainReportSummary:
    report_generated_utc = datetime.now(timezone.utc).isoformat()

    summary = (
        f"Post-train evaluation concluded with leakage_label={leakage_label}, "
        f"integrity_action={integrity_action}, integrity_score={integrity_score:.2f}."
    )

    return PostTrainReportSummary(
        report_id=f"PTR-{uuid4().hex[:10].upper()}",
        evaluation_id=evaluation_id,
        source=source,
        summary=summary,
        leakage_label=leakage_label,      # type: ignore[arg-type]
        integrity_action=integrity_action,  # type: ignore[arg-type]
        integrity_score=integrity_score,
        evidence_count=matched_span_count,
        top_reasons=top_reasons[:5],
        report_generated_utc=report_generated_utc,
    )


def analyze_posttrain_output(payload: PostTrainAnalyzeRequest) -> PostTrainAnalyzeResponse:
    similarity = assess_posttrain_similarity(
        reference_text=payload.reference_text,
        candidate_text=payload.candidate_output,
    )

    style = assess_style_mimicry(
        reference_text=payload.reference_text,
        candidate_text=payload.candidate_output,
    )

    leakage = detect_leakage(
        similarity=similarity,
        style=style,
    )

    integrity = compute_integrity_score(
        leakage=leakage,
        style=style,
        similarity=similarity,
    )

    evaluation_id = f"PTE-{uuid4().hex[:10].upper()}"

    report = _build_report(
        evaluation_id=evaluation_id,
        source=payload.source,
        leakage_label=leakage.label,
        integrity_action=integrity.action,
        integrity_score=integrity.model_integrity_score,
        matched_span_count=len(similarity.matched_spans),
        top_reasons=integrity.reasons,
    )

    evaluation_event = PostTrainEvaluationEvent(
        event_id=f"PTEV-{uuid4().hex[:10].upper()}",
        evaluation_id=evaluation_id,
        source=payload.source,
        leakage_label=leakage.label,
        leakage_confidence=leakage.confidence,
        integrity_score=integrity.model_integrity_score,
        integrity_action=integrity.action,
        leakage_risk=integrity.leakage_risk,
        matched_span_count=len(similarity.matched_spans),
        timestamp_utc=datetime.now(timezone.utc).isoformat(),
    )

    log_posttrain_evaluation(evaluation_event.model_dump())
    log_posttrain_report(report.model_dump())

    return PostTrainAnalyzeResponse(
        evaluation_id=evaluation_id,
        source=payload.source,
        reference_preview=safe_preview(payload.reference_text, limit=180),
        candidate_preview=safe_preview(payload.candidate_output, limit=180),
        similarity=similarity,
        style_mimicry=style,
        leakage_detection=leakage,
        integrity=integrity,
        report=report,
    )
