from datetime import datetime, timezone
from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    detail: str = Field(..., examples=["Invalid request payload"])


class HealthResponse(BaseModel):
    status: str = Field(..., examples=["ok"])
    service: str = Field(..., examples=["ScrapeShield AI"])
    version: str = Field(..., examples=["0.1.0"])
    timestamp_utc: datetime


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
