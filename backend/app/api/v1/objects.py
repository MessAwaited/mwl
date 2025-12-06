from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.infrastructure import InfrastructureObject
from app.models.user import User
from app.schemas.infrastructure import InfrastructureCreate, InfrastructureOut
from app.schemas.pagination import Page
from app.services.gamification import add_points
from app.services.objects import ObjectFilters, list_objects, nearest_objects
from app.utils.security import get_current_user

router = APIRouter()


@router.get("/", response_model=Page[InfrastructureOut])
def list_objects_endpoint(
    category: str | None = Query(None, description="Фильтр по категории"),
    search: str | None = Query(None, description="Поиск по названию"),
    verified_only: bool = Query(False, description="Показывать только проверенные"),
    bbox: str | None = Query(
        None,
        description="Границы области через запятую: lat_min,lat_max,lon_min,lon_max",
    ),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    bbox_tuple = None
    if bbox:
        try:
            parts = [float(x) for x in bbox.split(",")]
        except ValueError:
            raise HTTPException(status_code=400, detail="bbox должен содержать числа")
        if len(parts) != 4:
            raise HTTPException(status_code=400, detail="bbox должен содержать 4 числа")
        bbox_tuple = (parts[0], parts[1], parts[2], parts[3])

    total, objects = list_objects(
        db,
        ObjectFilters(
            category=category, verified_only=verified_only, search=search, bbox=bbox_tuple
        ),
        limit=limit,
        offset=offset,
    )
    return Page[InfrastructureOut](total=total, limit=limit, offset=offset, items=objects)


@router.get("/{object_id}", response_model=InfrastructureOut)
def get_object(object_id: int, db: Session = Depends(get_db)):
    obj = db.get(InfrastructureObject, object_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Объект не найден")
    return obj


@router.post("/", response_model=InfrastructureOut)
def create_object(
    data: InfrastructureCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    obj = InfrastructureObject(
        name=data.name,
        category=data.category,
        subtype=data.subtype,
        address=data.address,
        description=data.description,
        latitude=data.latitude,
        longitude=data.longitude,
        form_code=data.form_code,
        form_raw=data.form_raw,
        is_verified=False,  # пользовательские – на модерацию
        extra_data=data.extra_data,
    )
    db.add(obj)

    # геймификация: +5 баллов за добавление точки
    add_points(db, current_user, 5)

    db.commit()
    db.refresh(obj)
    return obj


@router.get("/near", response_model=List[InfrastructureOut])
def nearest(
    latitude: float = Query(..., description="Широта точки поиска"),
    longitude: float = Query(..., description="Долгота точки поиска"),
    radius_m: float = Query(1000, gt=0, description="Радиус в метрах"),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    objects = nearest_objects(
        db,
        latitude=latitude,
        longitude=longitude,
        radius_m=radius_m,
        limit=limit,
    )
    return objects
