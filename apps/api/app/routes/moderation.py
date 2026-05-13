from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.auth.dependencies import CurrentUser
from app.db.session import get_db
from app.schemas.moderation import FlagCreate, FlagResponse
from app.services import moderation_service

router = APIRouter(prefix="/api/moderation", tags=["moderation"])


@router.post(
    "/flags", response_model=FlagResponse, status_code=status.HTTP_201_CREATED
)
def create_flag(
    payload: FlagCreate,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> FlagResponse:
    flag = moderation_service.create_flag(db, user, payload)
    return FlagResponse.model_validate(flag)
