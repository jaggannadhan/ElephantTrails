import uuid
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.dependencies import CurrentUser
from app.db.session import get_db
from app.schemas.question import AnswerResponse
from app.services import qa_service

router = APIRouter(prefix="/api/answers", tags=["answers"])


@router.post("/{answer_id}/mark-verified", response_model=AnswerResponse)
def mark_verified(
    answer_id: uuid.UUID,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> AnswerResponse:
    return qa_service.mark_verified(db, user, answer_id)
