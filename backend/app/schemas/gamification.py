from pydantic import BaseModel


class Badge(BaseModel):
    code: str
    title: str
    description: str
    min_points: int


class GamificationSummary(BaseModel):
    points: int
    next_badge: Badge | None = None
    earned_badges: list[Badge]
