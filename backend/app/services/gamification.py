from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.gamification import Badge, GamificationSummary

BADGES = [
    Badge(code="novice", title="Новичок", description="Первый вклад в платформу", min_points=1),
    Badge(code="activist", title="Активист", description="50 очков за отзывы и объекты", min_points=50),
    Badge(code="expert", title="Городской эксперт", description="200 очков", min_points=200),
]


def add_points(db: Session, user: User, points: int) -> None:
    """Простая логика: просто увеличиваем счетчик очков."""
    user.points = (user.points or 0) + points
    db.add(user)


def summarize(user: User) -> GamificationSummary:
    earned = [badge for badge in BADGES if user.points >= badge.min_points]
    next_badge = None
    for badge in BADGES:
        if badge not in earned:
            next_badge = badge
            break
    return GamificationSummary(points=user.points, next_badge=next_badge, earned_badges=earned)
