from __future__ import annotations

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import ActivityDomain, ActivityStatus
from app.db.base import Base
from app.models._mixins import TimestampMixin, UUIDPKMixin


class Activity(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "activities"

    domain: Mapped[str] = mapped_column(
        String, nullable=False, default=ActivityDomain.AGRICULTURE.value, index=True
    )
    name_en: Mapped[str] = mapped_column(String, nullable=False, unique=True, index=True)
    name_ta: Mapped[str | None] = mapped_column(String, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String, nullable=False, default=ActivityStatus.PUBLISHED.value, index=True
    )
