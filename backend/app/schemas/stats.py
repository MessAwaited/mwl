from pydantic import BaseModel


class CategoryBreakdown(BaseModel):
    category: str
    count: int


class HealthIndex(BaseModel):
    value: float
    positive_objects: int
    negative_objects: int


class StatsSummary(BaseModel):
    total_objects: int
    average_rating: float | None
    categories: list[CategoryBreakdown]
    health_index: HealthIndex
