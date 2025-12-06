from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.gamification import Badge, GamificationSummary
from app.services.gamification import BADGES, summarize
from app.utils.security import get_current_user

router = APIRouter()


@router.get("/badges", response_model=list[Badge])
def list_badges():
    return BADGES


@router.get("/me", response_model=GamificationSummary)
def my_gamification(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    # current_user приходит из БД, так что актуальные очки уже есть
    return summarize(current_user)
