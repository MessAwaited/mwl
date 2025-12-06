from __future__ import annotations

from typing import Iterable, List, Optional, Tuple

from sqlalchemy import and_, func
from sqlalchemy.orm import Session

from app.models.infrastructure import InfrastructureObject
from app.models.review import Review
from app.utils.geo import haversine_distance_expr


class ObjectFilters:
    def __init__(
        self,
        *,
        category: Optional[str] = None,
        verified_only: bool = False,
        search: Optional[str] = None,
        bbox: Optional[Tuple[float, float, float, float]] = None,
    ):
        self.category = category
        self.verified_only = verified_only
        self.search = search
        self.bbox = bbox


def _apply_filters(query, filters: ObjectFilters):
    conditions: List = []
    if filters.category:
        conditions.append(InfrastructureObject.category == filters.category)
    if filters.verified_only:
        conditions.append(InfrastructureObject.is_verified.is_(True))
    if filters.search:
        like = f"%{filters.search.lower()}%"
        conditions.append(func.lower(InfrastructureObject.name).like(like))
    if filters.bbox:
        lat_min, lat_max, lon_min, lon_max = filters.bbox
        conditions.append(
            and_(
                InfrastructureObject.latitude >= lat_min,
                InfrastructureObject.latitude <= lat_max,
                InfrastructureObject.longitude >= lon_min,
                InfrastructureObject.longitude <= lon_max,
            )
        )
    if conditions:
        query = query.filter(and_(*conditions))
    return query


def list_objects(
    db: Session,
    filters: ObjectFilters,
    *,
    limit: int = 50,
    offset: int = 0,
):
    base_query = (
        db.query(InfrastructureObject, func.avg(Review.rating).label("avg_rating"))
        .outerjoin(Review, Review.object_id == InfrastructureObject.id)
        .group_by(InfrastructureObject.id)
    )
    filtered = _apply_filters(base_query, filters)
    total = filtered.count()
    rows: Iterable[tuple[InfrastructureObject, float | None]] = (
        filtered.order_by(InfrastructureObject.id).offset(offset).limit(limit).all()
    )
    objects: list[InfrastructureObject] = []
    for obj, avg_rating in rows:
        obj.average_rating = float(avg_rating) if avg_rating is not None else None  # type: ignore[attr-defined]
        objects.append(obj)
    return total, objects


def nearest_objects(
    db: Session,
    *,
    latitude: float,
    longitude: float,
    radius_m: float,
    limit: int = 20,
):
    distance_expr = haversine_distance_expr(
        latitude, longitude, InfrastructureObject.latitude, InfrastructureObject.longitude
    )
    query = (
        db.query(InfrastructureObject, distance_expr.label("distance"))
        .filter(distance_expr <= radius_m)
        .order_by(distance_expr)
    )
    rows = query.limit(limit).all()
    results: list[InfrastructureObject] = []
    for obj, distance in rows:
        obj.distance_m = float(distance) if distance is not None else None  # type: ignore[attr-defined]
        results.append(obj)
    return results
