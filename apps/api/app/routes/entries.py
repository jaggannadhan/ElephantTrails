import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.auth.dependencies import CurrentUser, get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas._pagination import Page
from app.schemas.activity import (
    ActivityEntryResponse,
    ActivityEntryUpdate,
    EndorsementToggleResponse,
    EntryCommentCreate,
    EntryCommentResponse,
)
from app.services import activity_service

router = APIRouter(prefix="/api/entries", tags=["entries"])

_optional_bearer = HTTPBearer(auto_error=False)


def _maybe_user(
    creds: Annotated[
        HTTPAuthorizationCredentials | None, Depends(_optional_bearer)
    ],
    db: Annotated[Session, Depends(get_db)],
) -> User | None:
    if creds is None:
        return None
    try:
        return get_current_user(creds, db)
    except Exception:
        return None


@router.get("", response_model=Page[ActivityEntryResponse])
def list_entries(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User | None, Depends(_maybe_user)],
    activity_id: uuid.UUID | None = None,
    district: str | None = None,
    author_id: uuid.UUID | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[ActivityEntryResponse]:
    items, total = activity_service.list_entries(
        db,
        activity_id=activity_id,
        district=district,
        author_id=author_id,
        page=page,
        page_size=page_size,
        current_user=current_user,
    )
    return Page(items=items, total=total, page=page, page_size=page_size)


@router.get("/{entry_id}", response_model=ActivityEntryResponse)
def get_entry(
    entry_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User | None, Depends(_maybe_user)],
) -> ActivityEntryResponse:
    return activity_service.get_entry(db, entry_id, current_user)


@router.patch("/{entry_id}", response_model=ActivityEntryResponse)
def update_entry(
    entry_id: uuid.UUID,
    payload: ActivityEntryUpdate,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> ActivityEntryResponse:
    return activity_service.update_entry(db, user, entry_id, payload)


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(
    entry_id: uuid.UUID,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> None:
    activity_service.delete_entry(db, user, entry_id)


@router.post("/{entry_id}/endorse", response_model=EndorsementToggleResponse)
def toggle_endorse(
    entry_id: uuid.UUID,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> EndorsementToggleResponse:
    return activity_service.toggle_endorsement(db, user, entry_id)


@router.get("/{entry_id}/comments", response_model=list[EntryCommentResponse])
def list_entry_comments(
    entry_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
) -> list[EntryCommentResponse]:
    return activity_service.list_comments(db, entry_id)


@router.post(
    "/{entry_id}/comments",
    response_model=EntryCommentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_entry_comment(
    entry_id: uuid.UUID,
    payload: EntryCommentCreate,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> EntryCommentResponse:
    return activity_service.create_comment(db, user, entry_id, payload)
