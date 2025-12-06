from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.stats import CategoryBreakdown, HealthIndex, StatsSummary
from app.services import analytics

router = APIRouter()


@router.get("/summary", response_model=StatsSummary)
def summary(db: Session = Depends(get_db)):
    counts = analytics.category_breakdown(db)
    total = analytics.total_objects(db)
    avg_rating = analytics.reviews_average(db)
    positive, negative, value = analytics.health_index(db)

    categories = [
        CategoryBreakdown(category=category, count=count)
        for category, count in sorted(counts.items())
    ]

    return StatsSummary(
        total_objects=total,
        average_rating=avg_rating,
        categories=categories,
        health_index=HealthIndex(
            value=round(value, 3),
            positive_objects=positive,
            negative_objects=negative,
        ),
    )
