from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.infrastructure import InfrastructureObject
from app.models.review import Review
from app.models.user import User
from app.schemas.review import ReviewCreate, ReviewOut
from app.services.gamification import add_points
from app.services.sentiment import analyze_sentiment
from app.utils.security import get_current_user

router = APIRouter()


@router.get("/object/{object_id}", response_model=List[ReviewOut])
def get_reviews_for_object(object_id: int, db: Session = Depends(get_db)):
    obj = db.get(InfrastructureObject, object_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Объект не найден")
    return (
        db.query(Review)
        .filter(Review.object_id == object_id)
        .order_by(Review.created_at.desc())
        .all()
    )


@router.post("/object/{object_id}", response_model=ReviewOut)
def create_review(
    object_id: int,
    data: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    obj = db.get(InfrastructureObject, object_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Объект не найден")

    if not (1 <= data.rating <= 5):
        raise HTTPException(status_code=400, detail="Рейтинг должен быть от 1 до 5")

    existing = (
        db.query(Review)
        .filter(Review.object_id == object_id, Review.user_id == current_user.id)
        .first()
    )
    if existing:
        existing.rating = data.rating
        existing.comment = data.comment
        if data.comment:
            _, _, sentiment_value = analyze_sentiment(data.comment)
            existing.sentiment = sentiment_value
        review = existing
    else:
        review = Review(
            object_id=object_id,
            user_id=current_user.id,
            rating=data.rating,
            comment=data.comment,
            is_verified=True,
        )
        if data.comment:
            _, _, sentiment_value = analyze_sentiment(data.comment)
            review.sentiment = sentiment_value
        db.add(review)
        add_points(db, current_user, 2)  # +2 очка за отзыв

    db.commit()
    db.refresh(review)
    return review
