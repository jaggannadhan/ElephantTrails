import uuid

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.enums import TrailMemberRole, TrailType
from app.models.crop import Crop
from app.models.trail import Trail, TrailMember
from app.models.user import User
from app.schemas.crop import CropResponse
from app.schemas.trail import TrailCreate, TrailDetail, TrailSummary
from app.services.profile_service import user_summary


def _detail(db: Session, trail: Trail) -> TrailDetail:
    member_count = db.execute(
        select(func.count(TrailMember.id)).where(TrailMember.trail_id == trail.id)
    ).scalar_one()
    crop_payload = (
        CropResponse.model_validate(trail.crop) if trail.crop is not None else None
    )
    return TrailDetail(
        id=trail.id,
        name_en=trail.name_en,
        name_ta=trail.name_ta,
        description=trail.description,
        trail_type=TrailType(trail.trail_type),
        district=trail.district,
        crop=crop_payload,
        creator=user_summary(db, trail.creator),
        member_count=member_count,
        created_at=trail.created_at,
        updated_at=trail.updated_at,
    )


def list_trails(
    db: Session,
    district: str | None,
    trail_type: TrailType | None,
    crop_id: uuid.UUID | None,
    page: int,
    page_size: int,
) -> tuple[list[TrailSummary], int]:
    base = select(Trail)
    if district:
        base = base.where(Trail.district == district)
    if trail_type:
        base = base.where(Trail.trail_type == trail_type.value)
    if crop_id:
        base = base.where(Trail.crop_id == crop_id)

    total = db.execute(
        select(func.count()).select_from(base.subquery())
    ).scalar_one()
    rows = db.execute(
        base.order_by(Trail.name_en)
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).scalars().all()
    return [TrailSummary.model_validate(t) for t in rows], total


def get_trail(db: Session, trail_id: uuid.UUID) -> TrailDetail:
    trail = db.get(Trail, trail_id)
    if trail is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Trail not found"
        )
    return _detail(db, trail)


def create_trail(db: Session, user: User, payload: TrailCreate) -> TrailDetail:
    if payload.crop_id and db.get(Crop, payload.crop_id) is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Unknown crop_id"
        )
    trail = Trail(
        name_en=payload.name_en,
        name_ta=payload.name_ta,
        description=payload.description,
        trail_type=payload.trail_type.value,
        district=payload.district,
        crop_id=payload.crop_id,
        created_by=user.id,
    )
    db.add(trail)
    db.flush()
    db.add(
        TrailMember(
            trail_id=trail.id,
            user_id=user.id,
            member_role=TrailMemberRole.OWNER.value,
        )
    )
    db.commit()
    db.refresh(trail)
    return _detail(db, trail)


def join_trail(db: Session, user: User, trail_id: uuid.UUID) -> TrailMember:
    trail = db.get(Trail, trail_id)
    if trail is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Trail not found"
        )
    existing = db.execute(
        select(TrailMember)
        .where(TrailMember.trail_id == trail_id)
        .where(TrailMember.user_id == user.id)
    ).scalar_one_or_none()
    if existing is not None:
        return existing
    member = TrailMember(
        trail_id=trail_id,
        user_id=user.id,
        member_role=TrailMemberRole.MEMBER.value,
    )
    db.add(member)
    db.commit()
    db.refresh(member)
    return member
