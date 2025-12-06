from datetime import datetime

from pydantic import BaseModel, Field


class ReviewBase(BaseModel):
    rating: int = Field(..., ge=1, le=5, description="Оценка от 1 до 5")
    comment: str | None = Field(default=None, max_length=2_000)


class ReviewCreate(ReviewBase):
    pass


class ReviewOut(ReviewBase):
    id: int
    user_id: int
    object_id: int
    created_at: datetime
    sentiment: int | None = None

    class Config:
        orm_mode = True
