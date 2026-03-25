from fastapi import APIRouter

from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.posttrain import router as posttrain_router
from app.api.v1.endpoints.pretrain import router as pretrain_router
from app.api.v1.endpoints.runtime import router as runtime_router
from app.api.v1.endpoints.training_guard import router as training_guard_router


api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(pretrain_router)
api_router.include_router(training_guard_router)
api_router.include_router(posttrain_router)
api_router.include_router(runtime_router)
