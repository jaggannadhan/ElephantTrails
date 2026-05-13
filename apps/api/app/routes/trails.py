import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.auth.dependencies import CurrentUser
from app.core.enums import (
    PostContentType,
    QuestionStatus,
    QuestionUrgency,
    TrailType,
)
from app.db.session import get_db
from app.schemas._pagination import Page
from app.schemas.post import PostResponse
from app.schemas.question import QuestionSummary
from app.schemas.trail import (
    TrailCreate,
    TrailDetail,
    TrailMembershipResponse,
    TrailSummary,
)
from app.services import post_service, qa_service, trail_service

router = APIRouter(prefix="/api/trails", tags=["trails"])


@router.get("", response_model=Page[TrailSummary])
def list_trails(
    db: Annotated[Session, Depends(get_db)],
    district: str | None = None,
    trail_type: TrailType | None = None,
    crop_id: uuid.UUID | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[TrailSummary]:
    items, total = trail_service.list_trails(
        db, district, trail_type, crop_id, page, page_size
    )
    return Page(items=items, total=total, page=page, page_size=page_size)


@router.post("", response_model=TrailDetail, status_code=status.HTTP_201_CREATED)
def create_trail(
    payload: TrailCreate,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> TrailDetail:
    return trail_service.create_trail(db, user, payload)


@router.get("/{trail_id}", response_model=TrailDetail)
def get_trail(
    trail_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
) -> TrailDetail:
    return trail_service.get_trail(db, trail_id)


@router.post(
    "/{trail_id}/join",
    response_model=TrailMembershipResponse,
    status_code=status.HTTP_201_CREATED,
)
def join_trail(
    trail_id: uuid.UUID,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> TrailMembershipResponse:
    member = trail_service.join_trail(db, user, trail_id)
    return TrailMembershipResponse.model_validate(member)


@router.get("/{trail_id}/posts", response_model=Page[PostResponse])
def list_trail_posts(
    trail_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
    content_type: PostContentType | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[PostResponse]:
    # 404 if trail missing
    trail_service.get_trail(db, trail_id)
    items, total = post_service.list_posts(
        db,
        trail_id=trail_id,
        crop_id=None,
        district=None,
        content_type=content_type,
        author_id=None,
        page=page,
        page_size=page_size,
    )
    return Page(items=items, total=total, page=page, page_size=page_size)


@router.get("/{trail_id}/questions", response_model=Page[QuestionSummary])
def list_trail_questions(
    trail_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
    status_: Annotated[QuestionStatus | None, Query(alias="status")] = None,
    urgency: QuestionUrgency | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[QuestionSummary]:
    trail_service.get_trail(db, trail_id)
    items, total = qa_service.list_questions(
        db,
        trail_id=trail_id,
        crop_id=None,
        district=None,
        urgency=urgency,
        qstatus=status_,
        author_id=None,
        page=page,
        page_size=page_size,
    )
    return Page(items=items, total=total, page=page, page_size=page_size)
