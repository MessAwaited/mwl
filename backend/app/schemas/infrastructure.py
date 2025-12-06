from datetime import datetime

from pydantic import BaseModel, Field


class InfrastructureBase(BaseModel):
    name: str = Field(..., description="Название объекта")
    category: str = Field(..., description="Код категории: shops, sports и т.д.")
    subtype: str | None = None
    address: str | None = None
    description: str | None = None
    latitude: float
    longitude: float
    extra_data: dict | None = Field(
        default=None,
        description="Произвольные атрибуты из Excel/форм",
    )


class InfrastructureCreate(InfrastructureBase):
    form_code: str | None = None
    form_raw: str | None = None


class InfrastructureOut(InfrastructureBase):
    id: int
    is_verified: bool
    created_at: datetime | None = None
    updated_at: datetime | None = None
    average_rating: float | None = None
    distance_m: float | None = Field(
        default=None,
        description="Расстояние до точки поиска, м (для near-запросов)",
    )

    class Config:
        orm_mode = True
