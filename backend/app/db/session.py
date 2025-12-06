from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings

connect_args = {}
engine_kwargs = {"future": True}
if settings.DATABASE_URL.startswith("sqlite"):
    # SQLite в тестах и локальной разработке требует отключить проверку потока
    connect_args = {"check_same_thread": False}
    # Для :memory: используем StaticPool, чтобы соединение сохранялось между сессиями
    if ":memory:" in settings.DATABASE_URL:
        engine_kwargs["poolclass"] = StaticPool

engine = create_engine(settings.DATABASE_URL, connect_args=connect_args, **engine_kwargs)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
