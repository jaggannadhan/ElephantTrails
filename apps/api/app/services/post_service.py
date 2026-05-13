import uuid

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.enums import PostContentType, TrustLabel, UserRole
from app.core.risky_content import has_risky_content
from app.models.crop import Crop
from app.models.post import Post, PostComment
from app.models.trail import Trail
from app.models.user import User
from app.schemas.crop import CropResponse
from app.schemas.post import (
    CommentCreate,
    CommentResponse,
    PostCreate,
    PostResponse,
    PostUpdate,
    _TrailRef,
)
from app.services.permissions import is_verified_agronomist
from app.services.profile_service import user_summary


def _resolve_trust_label(
    db: Session, author: User, content: str, title: str | None
) -> TrustLabel:
    if has_risky_content(content, title):
        return TrustLabel.NEEDS_LOCAL_VALIDATION
    if is_verified_agronomist(db, author):
        return TrustLabel.EXPERT_INSIGHT
    return TrustLabel.COMMUNITY_EXPERIENCE


def _post_response(db: Session, post: Post) -> PostResponse:
    return PostResponse(
        id=post.id,
        title=post.title,
        content=post.content,
        content_type=PostContentType(post.content_type),
        trust_label=TrustLabel(post.trust_label),
        district=post.district,
        author=user_summary(db, post.author),
        trail=_TrailRef.model_validate(post.trail) if post.trail else None,
        crop=CropResponse.model_validate(post.crop) if post.crop else None,
        created_at=post.created_at,
        updated_at=post.updated_at,
    )


def _validate_refs(
    db: Session, trail_id: uuid.UUID | None, crop_id: uuid.UUID | None
) -> None:
    if trail_id and db.get(Trail, trail_id) is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Unknown trail_id"
        )
    if crop_id and db.get(Crop, crop_id) is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Unknown crop_id"
        )


def list_posts(
    db: Session,
    *,
    trail_id: uuid.UUID | None,
    crop_id: uuid.UUID | None,
    district: str | None,
    content_type: PostContentType | None,
    author_id: uuid.UUID | None,
    page: int,
    page_size: int,
) -> tuple[list[PostResponse], int]:
    base = select(Post).options(
        selectinload(Post.author),
        selectinload(Post.trail),
        selectinload(Post.crop),
    )
    if trail_id:
        base = base.where(Post.trail_id == trail_id)
    if crop_id:
        base = base.where(Post.crop_id == crop_id)
    if district:
        base = base.where(Post.district == district)
    if content_type:
        base = base.where(Post.content_type == content_type.value)
    if author_id:
        base = base.where(Post.author_id == author_id)

    total = db.execute(
        select(func.count()).select_from(base.subquery())
    ).scalar_one()
    rows = db.execute(
        base.order_by(Post.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).scalars().all()
    return [_post_response(db, p) for p in rows], total


def get_post(db: Session, post_id: uuid.UUID) -> PostResponse:
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    return _post_response(db, post)


def create_post(db: Session, user: User, payload: PostCreate) -> PostResponse:
    _validate_refs(db, payload.trail_id, payload.crop_id)
    post = Post(
        author_id=user.id,
        trail_id=payload.trail_id,
        title=payload.title,
        content=payload.content,
        crop_id=payload.crop_id,
        district=payload.district,
        content_type=payload.content_type.value,
        trust_label=_resolve_trust_label(db, user, payload.content, payload.title).value,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return _post_response(db, post)


def update_post(
    db: Session, user: User, post_id: uuid.UUID, payload: PostUpdate
) -> PostResponse:
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    if post.author_id != user.id and user.role != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed"
        )
    data = payload.model_dump(exclude_unset=True)
    if "trail_id" in data or "crop_id" in data:
        _validate_refs(
            db,
            data.get("trail_id", post.trail_id),
            data.get("crop_id", post.crop_id),
        )
    for field, value in data.items():
        if field == "content_type" and value is not None:
            post.content_type = value.value
        else:
            setattr(post, field, value)
    if "content" in data or "title" in data:
        post.trust_label = _resolve_trust_label(
            db, post.author, post.content, post.title
        ).value
    db.commit()
    db.refresh(post)
    return _post_response(db, post)


def delete_post(db: Session, user: User, post_id: uuid.UUID) -> None:
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    if post.author_id != user.id and user.role != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed"
        )
    db.delete(post)
    db.commit()


def list_comments(
    db: Session, post_id: uuid.UUID
) -> list[CommentResponse]:
    if db.get(Post, post_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    rows = db.execute(
        select(PostComment)
        .where(PostComment.post_id == post_id)
        .order_by(PostComment.created_at.asc())
    ).scalars().all()
    return [
        CommentResponse(
            id=c.id,
            post_id=c.post_id,
            content=c.content,
            author=user_summary(db, c.author),
            created_at=c.created_at,
        )
        for c in rows
    ]


def create_comment(
    db: Session, user: User, post_id: uuid.UUID, payload: CommentCreate
) -> CommentResponse:
    if db.get(Post, post_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    comment = PostComment(post_id=post_id, author_id=user.id, content=payload.content)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return CommentResponse(
        id=comment.id,
        post_id=comment.post_id,
        content=comment.content,
        author=user_summary(db, user),
        created_at=comment.created_at,
    )
