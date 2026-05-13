import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.auth.dependencies import CurrentUser
from app.db.session import get_db
from app.models.user import User
from app.schemas._pagination import Page
from app.schemas.user import (
    AgronomistDirectoryItem,
    UserMeResponse,
    UserMeUpdate,
    UserPublicResponse,
)
from app.services.profile_service import (
    list_agronomists,
    me_response,
    public_response,
    update_me,
)

router = APIRouter(prefix="/api", tags=["users"])


@router.get("/users/me", response_model=UserMeResponse)
def get_me(
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> UserMeResponse:
    return me_response(db, user)


@router.patch("/users/me", response_model=UserMeResponse)
def patch_me(
    payload: UserMeUpdate,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> UserMeResponse:
    update_me(db, user, payload)
    return me_response(db, user)


@router.get("/users/{user_id}", response_model=UserPublicResponse)
def get_user(
    user_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
) -> UserPublicResponse:
    target = db.get(User, user_id)
    if target is None or not target.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return public_response(db, target)


@router.get("/agronomists", response_model=Page[AgronomistDirectoryItem])
def list_agronomists_endpoint(
    db: Annotated[Session, Depends(get_db)],
    district: str | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[AgronomistDirectoryItem]:
    items, total = list_agronomists(db, district, page, page_size)
    return Page(items=items, total=total, page=page, page_size=page_size)
