from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.dependencies import CurrentUser
from app.db.session import get_db
from app.schemas.verification import VerificationCreate, VerificationResponse
from app.services import verification_service

router = APIRouter(prefix="/api/verifications", tags=["verifications"])


@router.post(
    "", response_model=VerificationResponse, status_code=status.HTTP_201_CREATED
)
def submit(
    payload: VerificationCreate,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> VerificationResponse:
    record = verification_service.submit_verification(db, user, payload)
    return VerificationResponse.model_validate(record)


@router.get("/me", response_model=VerificationResponse | None)
def my(
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> VerificationResponse | None:
    record = verification_service.my_verification(db, user)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No verification request found",
        )
    return VerificationResponse.model_validate(record)
