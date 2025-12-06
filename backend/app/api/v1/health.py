from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.health import HealthCheck

router = APIRouter()


@router.get("", response_model=HealthCheck)
def health(db: Session = Depends(get_db)):
    # Простая проверка соединения с базой: выполняем lightweight запрос
    db.execute(text("SELECT 1"))
    return HealthCheck(status="ok", database="available")
