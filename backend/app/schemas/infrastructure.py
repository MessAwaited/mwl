from pydantic import BaseModel


class InfrastructureBase(BaseModel):
    name: str
    category: str
    subtype: str | None = None
    address: str | None = None
    description: str | None = None
    latitude: float
    longitude: float


class InfrastructureCreate(InfrastructureBase):
    form_code: str | None = None
    form_raw: str | None = None


class InfrastructureOut(InfrastructureBase):
    id: int
    is_verified: bool

    class Config:
        orm_mode = True
