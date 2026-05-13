import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.auth.dependencies import CurrentUser
from app.core.enums import PostContentType
from app.db.session import get_db
from app.schemas._pagination import Page
from app.schemas.post import (
    CommentCreate,
    CommentResponse,
    PostCreate,
    PostResponse,
    PostUpdate,
)
from app.services import post_service

router = APIRouter(prefix="/api/posts", tags=["posts"])


@router.get("", response_model=Page[PostResponse])
def list_posts(
    db: Annotated[Session, Depends(get_db)],
    trail_id: uuid.UUID | None = None,
    crop_id: uuid.UUID | None = None,
    district: str | None = None,
    content_type: PostContentType | None = None,
    author_id: uuid.UUID | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[PostResponse]:
    items, total = post_service.list_posts(
        db,
        trail_id=trail_id,
        crop_id=crop_id,
        district=district,
        content_type=content_type,
        author_id=author_id,
        page=page,
        page_size=page_size,
    )
    return Page(items=items, total=total, page=page, page_size=page_size)


@router.post("", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post(
    payload: PostCreate,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> PostResponse:
    return post_service.create_post(db, user, payload)


@router.get("/{post_id}", response_model=PostResponse)
def get_post(
    post_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
) -> PostResponse:
    return post_service.get_post(db, post_id)


@router.patch("/{post_id}", response_model=PostResponse)
def update_post(
    post_id: uuid.UUID,
    payload: PostUpdate,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> PostResponse:
    return post_service.update_post(db, user, post_id, payload)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(
    post_id: uuid.UUID,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> None:
    post_service.delete_post(db, user, post_id)


@router.get("/{post_id}/comments", response_model=list[CommentResponse])
def list_comments(
    post_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
) -> list[CommentResponse]:
    return post_service.list_comments(db, post_id)


@router.post(
    "/{post_id}/comments",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_comment(
    post_id: uuid.UUID,
    payload: CommentCreate,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> CommentResponse:
    return post_service.create_comment(db, user, post_id, payload)
