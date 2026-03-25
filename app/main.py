from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.services.embeddings import get_embedding_model


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    get_embedding_model()
    yield


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )

    app.include_router(api_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
