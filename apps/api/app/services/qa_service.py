import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.enums import QuestionStatus, QuestionUrgency
from app.models.answer import Answer
from app.models.crop import Crop
from app.models.question import Question
from app.models.trail import Trail
from app.models.user import User
from app.schemas.crop import CropResponse
from app.schemas.question import (
    AnswerCreate,
    AnswerResponse,
    QuestionCreate,
    QuestionDetail,
    QuestionSummary,
    _TrailRef,
)
from app.services.permissions import can_verify_answers, is_verified_agronomist
from app.services.profile_service import user_summary


def _validate_refs(
    db: Session, trail_id: uuid.UUID | None, crop_id: uuid.UUID | None
) -> None:
    if trail_id and db.get(Trail, trail_id) is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Unknown trail_id"
        )
    if crop_id and db.get(Crop, crop_id) is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Unknown crop_id"
        )


def _answer_count(db: Session, question_id: uuid.UUID) -> int:
    return db.execute(
        select(func.count(Answer.id)).where(Answer.question_id == question_id)
    ).scalar_one()


def _question_summary(db: Session, q: Question) -> QuestionSummary:
    return QuestionSummary(
        id=q.id,
        title=q.title,
        description=q.description,
        district=q.district,
        urgency=QuestionUrgency(q.urgency),
        status=QuestionStatus(q.status),
        author=user_summary(db, q.author),
        crop=CropResponse.model_validate(q.crop) if q.crop else None,
        trail=_TrailRef.model_validate(q.trail) if q.trail else None,
        answer_count=_answer_count(db, q.id),
        created_at=q.created_at,
        updated_at=q.updated_at,
    )


def _answer_response(db: Session, a: Answer) -> AnswerResponse:
    return AnswerResponse(
        id=a.id,
        question_id=a.question_id,
        content=a.content,
        is_expert_answer=a.is_expert_answer,
        is_verified=a.is_verified,
        verified_by=a.verified_by,
        verified_at=a.verified_at,
        author=user_summary(db, a.author),
        created_at=a.created_at,
        updated_at=a.updated_at,
    )


def list_questions(
    db: Session,
    *,
    trail_id: uuid.UUID | None,
    crop_id: uuid.UUID | None,
    district: str | None,
    urgency: QuestionUrgency | None,
    qstatus: QuestionStatus | None,
    author_id: uuid.UUID | None,
    page: int,
    page_size: int,
) -> tuple[list[QuestionSummary], int]:
    base = select(Question).options(
        selectinload(Question.author),
        selectinload(Question.trail),
        selectinload(Question.crop),
    )
    if trail_id:
        base = base.where(Question.trail_id == trail_id)
    if crop_id:
        base = base.where(Question.crop_id == crop_id)
    if district:
        base = base.where(Question.district == district)
    if urgency:
        base = base.where(Question.urgency == urgency.value)
    if qstatus:
        base = base.where(Question.status == qstatus.value)
    if author_id:
        base = base.where(Question.author_id == author_id)

    total = db.execute(
        select(func.count()).select_from(base.subquery())
    ).scalar_one()
    rows = db.execute(
        base.order_by(Question.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).scalars().all()
    return [_question_summary(db, q) for q in rows], total


def get_question(db: Session, question_id: uuid.UUID) -> QuestionDetail:
    q = db.get(Question, question_id)
    if q is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Question not found"
        )
    summary = _question_summary(db, q)
    answers = db.execute(
        select(Answer)
        .where(Answer.question_id == question_id)
        .order_by(Answer.is_verified.desc(), Answer.created_at.asc())
    ).scalars().all()
    return QuestionDetail(
        **summary.model_dump(),
        answers=[_answer_response(db, a) for a in answers],
    )


def create_question(
    db: Session, user: User, payload: QuestionCreate
) -> QuestionSummary:
    _validate_refs(db, payload.trail_id, payload.crop_id)
    q = Question(
        author_id=user.id,
        title=payload.title,
        description=payload.description,
        crop_id=payload.crop_id,
        district=payload.district,
        trail_id=payload.trail_id,
        urgency=payload.urgency.value,
        status=QuestionStatus.OPEN.value,
    )
    db.add(q)
    db.commit()
    db.refresh(q)
    return _question_summary(db, q)


def create_answer(
    db: Session, user: User, question_id: uuid.UUID, payload: AnswerCreate
) -> AnswerResponse:
    q = db.get(Question, question_id)
    if q is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Question not found"
        )
    expert = is_verified_agronomist(db, user)
    answer = Answer(
        question_id=q.id,
        author_id=user.id,
        content=payload.content,
        is_expert_answer=expert,
        is_verified=False,
    )
    db.add(answer)
    if q.status == QuestionStatus.OPEN.value:
        q.status = QuestionStatus.ANSWERED.value
    db.commit()
    db.refresh(answer)
    return _answer_response(db, answer)


def mark_verified(
    db: Session, user: User, answer_id: uuid.UUID
) -> AnswerResponse:
    if not can_verify_answers(db, user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins or verified agronomists can verify answers",
        )
    answer = db.get(Answer, answer_id)
    if answer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Answer not found"
        )
    if answer.is_verified:
        return _answer_response(db, answer)
    answer.is_verified = True
    answer.verified_by = user.id
    answer.verified_at = datetime.now(timezone.utc)
    question = db.get(Question, answer.question_id)
    if question is not None:
        question.status = QuestionStatus.VERIFIED.value
    db.commit()
    db.refresh(answer)
    return _answer_response(db, answer)
