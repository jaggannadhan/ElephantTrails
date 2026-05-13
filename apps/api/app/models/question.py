from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import QuestionStatus, QuestionUrgency
from app.db.base import Base
from app.models._mixins import TimestampMixin, UUIDPKMixin

if TYPE_CHECKING:
    from app.models.answer import Answer
    from app.models.crop import Crop
    from app.models.trail import Trail
    from app.models.user import User


class Question(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "questions"

    author_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    crop_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("crops.id", ondelete="SET NULL"),
        nullable=True,
    )
    district: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    trail_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("trails.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    urgency: Mapped[str] = mapped_column(
        String, nullable=False, default=QuestionUrgency.NORMAL.value
    )
    status: Mapped[str] = mapped_column(
        String, nullable=False, default=QuestionStatus.OPEN.value, index=True
    )

    author: Mapped[User] = relationship()
    crop: Mapped[Crop | None] = relationship()
    trail: Mapped[Trail | None] = relationship()
    answers: Mapped[list[Answer]] = relationship(
        back_populates="question", cascade="all, delete-orphan"
    )
