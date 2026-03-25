from typing import List

from fastapi import APIRouter, Query, status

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
from app.services.posttrain_service import (
    analyze_posttrain_output,
    build_prompt_suite,
    build_prompt_suite_batch,
    get_posttrain_integrity_summary,
    get_prompt_corpora,
    get_prompt_scenarios,
    get_recent_posttrain_evaluations,
    get_recent_posttrain_reports,
)

router = APIRouter(prefix="/posttrain", tags=["posttrain"])


@router.post(
    "/prompt-tests/generate",
    response_model=PromptSuiteResponse,
    status_code=status.HTTP_200_OK,
)
def generate_prompt_tests(payload: PromptSuiteRequest) -> PromptSuiteResponse:
    return build_prompt_suite(payload)


@router.post(
    "/prompt-tests/generate-batch",
    response_model=PromptBatchResponse,
    status_code=status.HTTP_200_OK,
)
def generate_prompt_tests_batch(payload: PromptBatchRequest) -> PromptBatchResponse:
    return build_prompt_suite_batch(payload)


@router.get(
    "/prompt-tests/scenarios",
    response_model=PromptScenarioCatalogResponse,
    status_code=status.HTTP_200_OK,
)
def list_prompt_scenarios() -> PromptScenarioCatalogResponse:
    return get_prompt_scenarios()


@router.get(
    "/prompt-tests/corpora",
    response_model=PromptCorpusLibraryResponse,
    status_code=status.HTTP_200_OK,
)
def list_prompt_corpora() -> PromptCorpusLibraryResponse:
    return get_prompt_corpora()


@router.post(
    "/analyze",
    response_model=PostTrainAnalyzeResponse,
    status_code=status.HTTP_200_OK,
)
def analyze_output(payload: PostTrainAnalyzeRequest) -> PostTrainAnalyzeResponse:
    return analyze_posttrain_output(payload)


@router.get(
    "/evaluations/recent",
    response_model=List[PostTrainEvaluationEvent],
    status_code=status.HTTP_200_OK,
)
def list_recent_evaluations(limit: int = Query(default=20, ge=1, le=100)) -> List[PostTrainEvaluationEvent]:
    return get_recent_posttrain_evaluations(limit=limit)


@router.get(
    "/reports/recent",
    response_model=List[PostTrainReportSummary],
    status_code=status.HTTP_200_OK,
)
def list_recent_reports(limit: int = Query(default=20, ge=1, le=100)) -> List[PostTrainReportSummary]:
    return get_recent_posttrain_reports(limit=limit)


@router.get(
    "/integrity-summary",
    response_model=PostTrainIntegritySummary,
    status_code=status.HTTP_200_OK,
)
def integrity_summary() -> PostTrainIntegritySummary:
    return get_posttrain_integrity_summary()
