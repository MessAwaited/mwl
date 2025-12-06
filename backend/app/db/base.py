from sqlalchemy.orm import declarative_base

Base = declarative_base()

# Импортируем модели, чтобы Base.metadata знала о них при create_all
# flake8: noqa
from app.models.user import User  # noqa: E402,F401
from app.models.infrastructure import InfrastructureObject  # noqa: E402,F401
from app.models.review import Review  # noqa: E402,F401
from app.models.moderation import ModerationReport  # noqa: E402,F401
