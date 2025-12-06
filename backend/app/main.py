from fastapi import FastAPI

from app.api.v1 import api_router
from app.db.base import Base
from app.db.session import engine


def create_app() -> FastAPI:
    app = FastAPI(title="MWL - Made With Love")

    # создаем таблицы, если их нет (пока без Alembic для простоты)
    Base.metadata.create_all(bind=engine)

    app.include_router(api_router)
    return app


app = create_app()
