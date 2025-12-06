from datetime import datetime

from pydantic import BaseModel, Field


class ModerationReportCreate(BaseModel):
    target_type: str = Field(..., pattern="^(object|review)$")
    target_id: int
    reason: str


class ModerationReportOut(ModerationReportCreate):
    id: int
    status: str
    created_at: datetime
    reporter_id: int | None = None
    resolved_by_id: int | None = None

    class Config:
        orm_mode = True
