from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserOut
from app.utils.security import get_current_user

router = APIRouter()


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.get("/leaderboard", response_model=List[UserOut])
def leaderboard(limit: int = 10, db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.points.desc()).limit(limit).all()
    return users
