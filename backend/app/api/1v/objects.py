from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.infrastructure import InfrastructureObject
from app.models.user import User
from app.schemas.infrastructure import InfrastructureCreate, InfrastructureOut
from app.services.gamification import add_points
from app.utils.security import get_current_user

router = APIRouter()


@router.get("/", response_model=List[InfrastructureOut])
def list_objects(
    category: str | None = Query(None),
    verified_only: bool = Query(False),
    db: Session = Depends(get_db),
):
    q = db.query(InfrastructureObject)
    if category:
        q = q.filter(InfrastructureObject.category == category)
    if verified_only:
        q = q.filter(InfrastructureObject.is_verified.is_(True))
    return q.all()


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
    )
    db.add(obj)

    # геймификация: +5 баллов за добавление точки
    add_points(db, current_user, 5)

    db.commit()
    db.refresh(obj)
    return obj
