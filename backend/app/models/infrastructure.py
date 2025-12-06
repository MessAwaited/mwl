from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Float, Integer, JSON, String, Text

from app.db.base import Base


class InfrastructureObject(Base):
    """
    Универсальная сущность для всех точек:
    - категории: waste, industry, advertising, catering, shops, sports, transport_stop, medical
    """

    __tablename__ = "infrastructure_objects"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(255), nullable=False)
    category = Column(String(50), nullable=False)       # shops, sports, ...
    subtype = Column(String(100), nullable=True)        # подтип из Excel/формы

    address = Column(Text, nullable=True)
    description = Column(Text, nullable=True)

    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    form_code = Column(String(50), nullable=True)       # cfForm
    form_raw = Column(Text, nullable=True)              # cfFormValue (строка JSON)

    extra_data = Column(JSON, nullable=True)            # гибкие атрибуты из Excel или форм

    is_verified = Column(Boolean, default=True)         # импортированные — доверяем
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )
