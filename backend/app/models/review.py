from datetime import datetime

from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship

from app.db.base import Base


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)

    object_id = Column(Integer, ForeignKey("infrastructure_objects.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    rating = Column(Integer, nullable=False)  # 1–5
    comment = Column(Text, nullable=True)

    sentiment = Column(Integer, nullable=True)     # -1, 0, +1 (AI позже)
    is_verified = Column(Boolean, default=True)    # на будущее под модерацию
    created_at = Column(DateTime, default=datetime.utcnow)

    obj = relationship("InfrastructureObject", backref="reviews")
    user = relationship("User", backref="reviews")
