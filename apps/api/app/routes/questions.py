import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.auth.dependencies import CurrentUser
from app.core.enums import QuestionStatus, QuestionUrgency
from app.db.session import get_db
from app.schemas._pagination import Page
from app.schemas.question import (
    AnswerCreate,
    AnswerResponse,
    QuestionCreate,
    QuestionDetail,
    QuestionSummary,
)
from app.services import qa_service

router = APIRouter(prefix="/api/questions", tags=["questions"])


@router.get("", response_model=Page[QuestionSummary])
def list_questions(
    db: Annotated[Session, Depends(get_db)],
    trail_id: uuid.UUID | None = None,
    crop_id: uuid.UUID | None = None,
    district: str | None = None,
    urgency: QuestionUrgency | None = None,
    status_: Annotated[QuestionStatus | None, Query(alias="status")] = None,
    author_id: uuid.UUID | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[QuestionSummary]:
    items, total = qa_service.list_questions(
        db,
        trail_id=trail_id,
        crop_id=crop_id,
        district=district,
        urgency=urgency,
        qstatus=status_,
        author_id=author_id,
        page=page,
        page_size=page_size,
    )
    return Page(items=items, total=total, page=page, page_size=page_size)


@router.post("", response_model=QuestionSummary, status_code=status.HTTP_201_CREATED)
def create_question(
    payload: QuestionCreate,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> QuestionSummary:
    return qa_service.create_question(db, user, payload)


@router.get("/{question_id}", response_model=QuestionDetail)
def get_question(
    question_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
) -> QuestionDetail:
    return qa_service.get_question(db, question_id)


@router.post(
    "/{question_id}/answers",
    response_model=AnswerResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_answer(
    question_id: uuid.UUID,
    payload: AnswerCreate,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> AnswerResponse:
    return qa_service.create_answer(db, user, question_id, payload)
