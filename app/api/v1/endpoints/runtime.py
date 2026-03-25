from typing import List

from fastapi import APIRouter, Query, status

from app.models.runtime import (
    RuntimeCheckRequest,
    RuntimeCheckResponse,
    RuntimePatternCatalogResponse,
    RuntimePromptScenarioCatalogResponse,
    RuntimeRecentCheck,
    RuntimeRecentReport,
    RuntimeSummaryResponse,
)
from app.services.runtime_monitor import (
    recent_runtime_checks,
    recent_runtime_reports,
    runtime_summary,
)
from app.services.runtime_prompt_guard import (
    runtime_pattern_catalog,
    runtime_prompt_scenario_catalog,
)
from app.services.runtime_service import evaluate_runtime_check


router = APIRouter(prefix="/runtime", tags=["runtime"])


@router.post(
    "/check",
    response_model=RuntimeCheckResponse,
    status_code=status.HTTP_200_OK,
)
def runtime_check(payload: RuntimeCheckRequest) -> RuntimeCheckResponse:
    return evaluate_runtime_check(payload)


@router.get(
    "/patterns",
    response_model=RuntimePatternCatalogResponse,
    status_code=status.HTTP_200_OK,
)
def get_runtime_patterns() -> RuntimePatternCatalogResponse:
    return runtime_pattern_catalog()


@router.get(
    "/prompt-scenarios",
    response_model=RuntimePromptScenarioCatalogResponse,
    status_code=status.HTTP_200_OK,
)
def get_runtime_prompt_scenarios() -> RuntimePromptScenarioCatalogResponse:
    return runtime_prompt_scenario_catalog()


@router.get(
    "/checks/recent",
    response_model=List[RuntimeRecentCheck],
    status_code=status.HTTP_200_OK,
)
def get_recent_runtime_checks(limit: int = Query(default=20, ge=1, le=100)) -> List[RuntimeRecentCheck]:
    return [RuntimeRecentCheck(**row) for row in recent_runtime_checks(limit=limit)]


@router.get(
    "/reports/recent",
    response_model=List[RuntimeRecentReport],
    status_code=status.HTTP_200_OK,
)
def get_recent_runtime_reports(limit: int = Query(default=20, ge=1, le=100)) -> List[RuntimeRecentReport]:
    return [RuntimeRecentReport(**row) for row in recent_runtime_reports(limit=limit)]


@router.get(
    "/summary",
    response_model=RuntimeSummaryResponse,
    status_code=status.HTTP_200_OK,
)
def get_runtime_summary() -> RuntimeSummaryResponse:
    return RuntimeSummaryResponse(**runtime_summary())
