from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import PostContentType, TrustLabel
from app.db.base import Base
from app.models._mixins import CreatedAtMixin, TimestampMixin, UUIDPKMixin

if TYPE_CHECKING:
    from app.models.crop import Crop
    from app.models.trail import Trail
    from app.models.user import User


class Post(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "posts"

    author_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    trail_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("trails.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    title: Mapped[str | None] = mapped_column(String, nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    crop_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("crops.id", ondelete="SET NULL"),
        nullable=True,
    )
    district: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    content_type: Mapped[str] = mapped_column(
        String, nullable=False, default=PostContentType.INSIGHT.value
    )
    trust_label: Mapped[str] = mapped_column(
        String, nullable=False, default=TrustLabel.COMMUNITY_EXPERIENCE.value
    )

    author: Mapped[User] = relationship(foreign_keys=[author_id])
    trail: Mapped[Trail | None] = relationship()
    crop: Mapped[Crop | None] = relationship()
    comments: Mapped[list[PostComment]] = relationship(
        back_populates="post", cascade="all, delete-orphan"
    )


class PostComment(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "post_comments"

    post_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("posts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    author_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)

    post: Mapped[Post] = relationship(back_populates="comments")
    author: Mapped[User] = relationship()
