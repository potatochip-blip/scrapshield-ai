from fastapi import APIRouter, HTTPException, Query, status

from app.models.pretrain import DataPassport, DatasetScanRequest, DatasetScanResponse
from app.models.stats import IndexStatsResponse, PassportStoreStatsResponse
from app.services.passport_service import build_passport_response
from app.services.passport_store import passport_store_stats, recent_passports
from app.services.vector_store import vector_store_stats

router = APIRouter(prefix="/pretrain", tags=["pretrain"])


@router.post(
    "/scan",
    response_model=DatasetScanResponse,
    status_code=status.HTTP_200_OK,
)
def scan_dataset(payload: DatasetScanRequest) -> DatasetScanResponse:
    try:
        return build_passport_response(payload)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to scan dataset: {exc}",
        ) from exc


@router.get(
    "/index/stats",
    response_model=IndexStatsResponse,
    status_code=status.HTTP_200_OK,
)
def get_index_stats() -> IndexStatsResponse:
    return IndexStatsResponse(**vector_store_stats())


@router.get(
    "/passports/stats",
    response_model=PassportStoreStatsResponse,
    status_code=status.HTTP_200_OK,
)
def get_passport_store_stats() -> PassportStoreStatsResponse:
    return PassportStoreStatsResponse(**passport_store_stats())


@router.get(
    "/passports/recent",
    response_model=list[DataPassport],
    status_code=status.HTTP_200_OK,
)
def get_recent_passports(limit: int = Query(default=10, ge=1, le=50)):
    return recent_passports(limit=limit)
