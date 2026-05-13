from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import AgentReviewStatus, EntryPublishStatus
from app.db.base import Base
from app.models._mixins import CreatedAtMixin, TimestampMixin, UUIDPKMixin

if TYPE_CHECKING:
    from app.models.activity import Activity
    from app.models.user import User


class ActivityEntry(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "activity_entries"

    activity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("activities.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    author_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    district: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    summary: Mapped[str | None] = mapped_column(String, nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    # Quantitative trade-off fields (all optional; if any set, sources required)
    capital_inr_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    capital_inr_max: Mapped[int | None] = mapped_column(Integer, nullable=True)
    time_to_revenue_months_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    time_to_revenue_months_max: Mapped[int | None] = mapped_column(Integer, nullable=True)
    land_required_acres_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    land_required_acres_max: Mapped[float | None] = mapped_column(Float, nullable=True)
    difficulty: Mapped[str | None] = mapped_column(String, nullable=True)
    market_demand_local: Mapped[str | None] = mapped_column(String, nullable=True)
    market_demand_state: Mapped[str | None] = mapped_column(String, nullable=True)
    market_demand_country: Mapped[str | None] = mapped_column(String, nullable=True)
    market_demand_international: Mapped[str | None] = mapped_column(String, nullable=True)

    # Citations: list of {title, url, accessed_at, notes}
    sources: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB, nullable=False, default=list
    )

    # Reserved for v2 agent-review pipeline; bypassed in v1.
    agent_review_status: Mapped[str] = mapped_column(
        String, nullable=False, default=AgentReviewStatus.BYPASSED.value, index=True
    )
    agent_review_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    agent_reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    publish_status: Mapped[str] = mapped_column(
        String, nullable=False, default=EntryPublishStatus.PUBLISHED.value, index=True
    )

    activity: Mapped[Activity] = relationship()
    author: Mapped[User] = relationship()
    endorsements: Mapped[list[EntryEndorsement]] = relationship(
        back_populates="entry", cascade="all, delete-orphan"
    )
    comments: Mapped[list[EntryComment]] = relationship(
        back_populates="entry", cascade="all, delete-orphan"
    )


class EntryEndorsement(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "entry_endorsements"
    __table_args__ = (
        UniqueConstraint("entry_id", "user_id", name="uq_entry_endorsement"),
    )

    entry_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("activity_entries.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    entry: Mapped[ActivityEntry] = relationship(back_populates="endorsements")
    user: Mapped[User] = relationship()


class EntryComment(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "entry_comments"

    entry_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("activity_entries.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    author_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)

    entry: Mapped[ActivityEntry] = relationship(back_populates="comments")
    author: Mapped[User] = relationship()
