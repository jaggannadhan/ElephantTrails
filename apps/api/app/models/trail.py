from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import TrailMemberRole
from app.db.base import Base
from app.models._mixins import CreatedAtMixin, TimestampMixin, UUIDPKMixin

if TYPE_CHECKING:
    from app.models.crop import Crop
    from app.models.user import User


class Trail(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "trails"

    name_en: Mapped[str] = mapped_column(String, nullable=False, index=True)
    name_ta: Mapped[str | None] = mapped_column(String, nullable=True)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    trail_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    district: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    crop_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("crops.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    crop: Mapped[Crop | None] = relationship()
    creator: Mapped[User] = relationship(foreign_keys=[created_by])
    members: Mapped[list[TrailMember]] = relationship(
        back_populates="trail", cascade="all, delete-orphan"
    )


class TrailMember(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "trail_members"
    __table_args__ = (UniqueConstraint("trail_id", "user_id", name="uq_trail_member"),)

    trail_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("trails.id", ondelete="CASCADE"),
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    member_role: Mapped[str] = mapped_column(
        String, nullable=False, default=TrailMemberRole.MEMBER.value
    )

    trail: Mapped[Trail] = relationship(back_populates="members")
    user: Mapped[User] = relationship()
