from pydantic import BaseModel


class IndexStatsResponse(BaseModel):
    path: str
    records: int


class PassportStoreStatsResponse(BaseModel):
    path: str
    records: int
