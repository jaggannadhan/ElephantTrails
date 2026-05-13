import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.auth.dependencies import AdminUser
from app.core.enums import ModerationStatus
from app.db.session import get_db
from app.schemas._pagination import Page
from app.schemas.activity import (
    ActivityCreate,
    ActivityDetail,
    ActivityUpdate,
)
from app.schemas.moderation import FlagResolveRequest, FlagResponse
from app.schemas.verification import (
    VerificationResponse,
    VerificationReviewRequest,
)
from app.services import activity_service, moderation_service, verification_service

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/verifications", response_model=Page[VerificationResponse])
def list_pending_verifications(
    admin: AdminUser,
    db: Annotated[Session, Depends(get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[VerificationResponse]:
    rows, total = verification_service.list_pending_for_admin(db, page, page_size)
    return Page(
        items=[VerificationResponse.model_validate(r) for r in rows],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post(
    "/verifications/{verification_id}/approve",
    response_model=VerificationResponse,
)
def approve_verification(
    verification_id: uuid.UUID,
    admin: AdminUser,
    db: Annotated[Session, Depends(get_db)],
    payload: VerificationReviewRequest = VerificationReviewRequest(),
) -> VerificationResponse:
    record = verification_service.approve(
        db, admin, verification_id, payload.review_notes
    )
    return VerificationResponse.model_validate(record)


@router.post(
    "/verifications/{verification_id}/reject",
    response_model=VerificationResponse,
)
def reject_verification(
    verification_id: uuid.UUID,
    admin: AdminUser,
    db: Annotated[Session, Depends(get_db)],
    payload: VerificationReviewRequest = VerificationReviewRequest(),
) -> VerificationResponse:
    record = verification_service.reject(
        db, admin, verification_id, payload.review_notes
    )
    return VerificationResponse.model_validate(record)


@router.get("/moderation/flags", response_model=Page[FlagResponse])
def list_flags(
    admin: AdminUser,
    db: Annotated[Session, Depends(get_db)],
    status_: Annotated[ModerationStatus | None, Query(alias="status")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[FlagResponse]:
    rows, total = moderation_service.list_for_admin(db, status_, page, page_size)
    return Page(
        items=[FlagResponse.model_validate(f) for f in rows],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post(
    "/moderation/flags/{flag_id}/resolve",
    response_model=FlagResponse,
)
def resolve_flag(
    flag_id: uuid.UUID,
    admin: AdminUser,
    db: Annotated[Session, Depends(get_db)],
    payload: FlagResolveRequest = FlagResolveRequest(),
) -> FlagResponse:
    flag = moderation_service.resolve(db, admin, flag_id, payload)
    return FlagResponse.model_validate(flag)


@router.post(
    "/activities",
    response_model=ActivityDetail,
    status_code=status.HTTP_201_CREATED,
)
def create_activity(
    payload: ActivityCreate,
    admin: AdminUser,
    db: Annotated[Session, Depends(get_db)],
) -> ActivityDetail:
    return activity_service.create_activity(db, payload)


@router.patch("/activities/{activity_id}", response_model=ActivityDetail)
def update_activity(
    activity_id: uuid.UUID,
    payload: ActivityUpdate,
    admin: AdminUser,
    db: Annotated[Session, Depends(get_db)],
) -> ActivityDetail:
    return activity_service.update_activity(db, activity_id, payload)
