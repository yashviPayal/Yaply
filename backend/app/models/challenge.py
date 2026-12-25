from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime

from ..db.database import Base


class Challenge(Base):
    __tablename__ = "challenges"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    title = Column(
        String(150),
        nullable=False
    )

    prompt = Column(
        Text,
        nullable=False
    )

    difficulty = Column(
        String(20),
        nullable=False,
        default="medium"
    )

    category = Column(
        String(50),
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )