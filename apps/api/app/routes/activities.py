import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.auth.dependencies import CurrentUser, get_current_user
from app.core.enums import ActivityDomain, ActivityStatus
from app.db.session import get_db
from app.models.user import User
from app.schemas._pagination import Page
from app.schemas.activity import (
    ActivityCompareResponse,
    ActivityDetail,
    ActivityEntryCreate,
    ActivityEntryResponse,
    EndorsementToggleResponse,
)
from app.services import activity_service

router = APIRouter(prefix="/api/activities", tags=["activities"])

_optional_bearer = HTTPBearer(auto_error=False)


def _maybe_user(
    creds: Annotated[
        HTTPAuthorizationCredentials | None, Depends(_optional_bearer)
    ],
    db: Annotated[Session, Depends(get_db)],
) -> User | None:
    """Resolve current user when a token is present; otherwise None."""
    if creds is None:
        return None
    try:
        return get_current_user(creds, db)
    except Exception:
        return None


@router.get("", response_model=Page[ActivityDetail])
def list_activities(
    db: Annotated[Session, Depends(get_db)],
    domain: ActivityDomain | None = None,
    status_: Annotated[ActivityStatus | None, Query(alias="status")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 50,
) -> Page[ActivityDetail]:
    items, total = activity_service.list_activities(
        db, domain, status_, page, page_size
    )
    return Page(items=items, total=total, page=page, page_size=page_size)


@router.get("/compare", response_model=ActivityCompareResponse)
def compare(
    ids: Annotated[str, Query(description="Comma-separated activity IDs (max 8)")],
    db: Annotated[Session, Depends(get_db)],
) -> ActivityCompareResponse:
    parsed: list[uuid.UUID] = []
    for raw in ids.split(","):
        raw = raw.strip()
        if not raw:
            continue
        try:
            parsed.append(uuid.UUID(raw))
        except ValueError:
            from fastapi import HTTPException

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid activity id: {raw}",
            ) from None
    return activity_service.compare_activities(db, parsed)


@router.get("/{activity_id}", response_model=ActivityDetail)
def get_activity(
    activity_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
) -> ActivityDetail:
    return activity_service.get_activity(db, activity_id)


@router.get("/{activity_id}/entries", response_model=Page[ActivityEntryResponse])
def list_activity_entries(
    activity_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User | None, Depends(_maybe_user)],
    district: str | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[ActivityEntryResponse]:
    activity_service.get_activity(db, activity_id)
    items, total = activity_service.list_entries(
        db,
        activity_id=activity_id,
        district=district,
        author_id=None,
        page=page,
        page_size=page_size,
        current_user=current_user,
    )
    return Page(items=items, total=total, page=page, page_size=page_size)


@router.post(
    "/{activity_id}/entries",
    response_model=ActivityEntryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_activity_entry(
    activity_id: uuid.UUID,
    payload: ActivityEntryCreate,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> ActivityEntryResponse:
    return activity_service.create_entry(db, user, activity_id, payload)
