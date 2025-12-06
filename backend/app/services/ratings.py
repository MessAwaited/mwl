from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.review import Review


def average_rating(db: Session) -> float | None:
    """Возвращает средний рейтинг по всем отзывам или None, если отзывов нет."""
    result = db.query(func.avg(Review.rating)).scalar()
    return float(result) if result is not None else None