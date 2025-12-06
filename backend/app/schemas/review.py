from datetime import datetime

from pydantic import BaseModel


class ReviewBase(BaseModel):
    rating: int
    comment: str | None = None


class ReviewCreate(ReviewBase):
    pass


class ReviewOut(ReviewBase):
    id: int
    user_id: int
    object_id: int
    created_at: datetime

    class Config:
        orm_mode = True
