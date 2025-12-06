from sqlalchemy.orm import Session

from app.models.user import User


def add_points(db: Session, user: User, points: int) -> None:
    """Простая логика: просто увеличиваем счетчик очков."""
    user.points = (user.points or 0) + points
    db.add(user)
