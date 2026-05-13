import uuid

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.enums import FlagContentType, ModerationStatus
from app.models.answer import Answer
from app.models.moderation import ModerationFlag
from app.models.post import Post, PostComment
from app.models.question import Question
from app.models.user import User
from app.schemas.moderation import FlagCreate, FlagResolveRequest


_TARGET_MODELS = {
    FlagContentType.POST: Post,
    FlagContentType.QUESTION: Question,
    FlagContentType.ANSWER: Answer,
    FlagContentType.COMMENT: PostComment,
}


def create_flag(
    db: Session, user: User, payload: FlagCreate
) -> ModerationFlag:
    target_model = _TARGET_MODELS[payload.content_type]
    if db.get(target_model, payload.content_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{payload.content_type.value} with that id was not found",
        )
    flag = ModerationFlag(
        content_type=payload.content_type.value,
        content_id=payload.content_id,
        reported_by=user.id,
        reason=payload.reason,
        status=ModerationStatus.OPEN.value,
    )
    db.add(flag)
    db.commit()
    db.refresh(flag)
    return flag


def list_for_admin(
    db: Session,
    fstatus: ModerationStatus | None,
    page: int,
    page_size: int,
) -> tuple[list[ModerationFlag], int]:
    base = select(ModerationFlag)
    if fstatus:
        base = base.where(ModerationFlag.status == fstatus.value)
    total = db.execute(
        select(func.count()).select_from(base.subquery())
    ).scalar_one()
    rows = db.execute(
        base.order_by(ModerationFlag.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).scalars().all()
    return rows, total


def resolve(
    db: Session,
    admin: User,
    flag_id: uuid.UUID,
    payload: FlagResolveRequest,
) -> ModerationFlag:
    flag = db.get(ModerationFlag, flag_id)
    if flag is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Flag not found"
        )
    if flag.status != ModerationStatus.OPEN.value:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Flag already {flag.status}",
        )
    if payload.new_status == ModerationStatus.OPEN:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="new_status must be RESOLVED or DISMISSED",
        )
    flag.status = payload.new_status.value
    flag.reviewed_by = admin.id
    db.commit()
    db.refresh(flag)
    return flag
