from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import CourseDifficulty, CourseStatus
from app.db.base import Base
from app.models._mixins import CreatedAtMixin, TimestampMixin, UUIDPKMixin

if TYPE_CHECKING:
    from app.models.user import User


class Course(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "courses"

    title_en: Mapped[str] = mapped_column(String, nullable=False, index=True)
    title_ta: Mapped[str | None] = mapped_column(String, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    difficulty: Mapped[str] = mapped_column(
        String, nullable=False, default=CourseDifficulty.BEGINNER.value
    )
    language: Mapped[str] = mapped_column(String, nullable=False, default="en")
    status: Mapped[str] = mapped_column(
        String, nullable=False, default=CourseStatus.DRAFT.value, index=True
    )

    creator: Mapped[User] = relationship()
    lessons: Mapped[list[Lesson]] = relationship(
        back_populates="course",
        cascade="all, delete-orphan",
        order_by="Lesson.order_index",
    )


class Lesson(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "lessons"

    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title_en: Mapped[str] = mapped_column(String, nullable=False)
    title_ta: Mapped[str | None] = mapped_column(String, nullable=True)
    content_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    content_ta: Mapped[str | None] = mapped_column(Text, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    course: Mapped[Course] = relationship(back_populates="lessons")


class Enrollment(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "enrollments"
    __table_args__ = (UniqueConstraint("user_id", "course_id", name="uq_enrollment"),)

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
    )
    progress_percent: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    user: Mapped[User] = relationship()
    course: Mapped[Course] = relationship()
