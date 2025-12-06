from collections import Counter

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.infrastructure import InfrastructureObject
from app.models.review import Review

POSITIVE_CATEGORIES = {"sports", "medical", "transport_stop", "parks", "education"}
NEGATIVE_CATEGORIES = {"waste", "industry", "advertising"}


def category_breakdown(db: Session) -> Counter:
    counts = Counter()
    for category, count in (
        db.query(InfrastructureObject.category, func.count())
        .group_by(InfrastructureObject.category)
        .all()
    ):
        counts[category] = count
    return counts


def health_index(db: Session) -> tuple[int, int, float]:
    counts = category_breakdown(db)
    positive = sum(counts.get(cat, 0) for cat in POSITIVE_CATEGORIES)
    negative = sum(counts.get(cat, 0) for cat in NEGATIVE_CATEGORIES)
    total = max(positive + negative, 1)
    value = (positive - negative) / total
    return positive, negative, value


def total_objects(db: Session) -> int:
    return db.query(func.count(InfrastructureObject.id)).scalar() or 0


def reviews_average(db: Session) -> float | None:
    result = db.query(func.avg(Review.rating)).scalar()
    return float(result) if result is not None else None
