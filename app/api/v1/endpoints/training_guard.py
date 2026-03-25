from fastapi import APIRouter, Query, status

from app.models.training_guard import (
    TrainingGuardBatchRequest,
    TrainingGuardBatchResponse,
    TrainingGuardEvaluateItemRequest,
    TrainingGuardItemResult,
    TrainingGuardStatsResponse,
)
from app.services.training_guard_service import (
    evaluate_training_guard_batch,
    evaluate_training_guard_item,
)
from app.services.training_monitor import (
    recent_training_alerts,
    recent_training_events,
    training_guard_stats,
)

router = APIRouter(prefix="/training-guard", tags=["training-guard"])


@router.post(
    "/evaluate-item",
    response_model=TrainingGuardItemResult,
    status_code=status.HTTP_200_OK,
)
def evaluate_item(payload: TrainingGuardEvaluateItemRequest) -> TrainingGuardItemResult:
    return evaluate_training_guard_item(payload)


@router.post(
    "/evaluate-batch",
    response_model=TrainingGuardBatchResponse,
    status_code=status.HTTP_200_OK,
)
def evaluate_batch(payload: TrainingGuardBatchRequest) -> TrainingGuardBatchResponse:
    return evaluate_training_guard_batch(payload)


@router.get("/alerts/recent", status_code=status.HTTP_200_OK)
def get_recent_alerts(limit: int = Query(default=20, ge=1, le=100)):
    return recent_training_alerts(limit=limit)


@router.get("/events/recent", status_code=status.HTTP_200_OK)
def get_recent_events(limit: int = Query(default=20, ge=1, le=100)):
    return recent_training_events(limit=limit)


@router.get(
    "/stats",
    response_model=TrainingGuardStatsResponse,
    status_code=status.HTTP_200_OK,
)
def get_training_guard_stats() -> TrainingGuardStatsResponse:
    return TrainingGuardStatsResponse(**training_guard_stats())
