from typing import Generic, List, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    total: int = Field(..., description="Полное количество записей по запросу")
    limit: int = Field(..., description="Сколько записей возвращено")
    offset: int = Field(..., description="Смещение выборки")
    items: List[T]
