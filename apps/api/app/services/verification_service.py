import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.enums import UserRole, VerificationStatus
from app.models.user import User
from app.models.verification import AgronomistVerification
from app.schemas.verification import VerificationCreate


def submit_verification(
    db: Session, user: User, payload: VerificationCreate
) -> AgronomistVerification:
    if user.role != UserRole.AGRONOMIST.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only agronomists can request verification",
        )
    open_existing = db.execute(
        select(AgronomistVerification)
        .where(AgronomistVerification.user_id == user.id)
        .where(
            AgronomistVerification.status.in_(
                [VerificationStatus.PENDING.value, VerificationStatus.APPROVED.value]
            )
        )
        .limit(1)
    ).scalar_one_or_none()
    if open_existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"You already have a {open_existing.status} verification",
        )

    record = AgronomistVerification(
        user_id=user.id,
        qualification_title=payload.qualification_title,
        institution=payload.institution,
        years_of_experience=payload.years_of_experience,
        document_url=payload.document_url,
        status=VerificationStatus.PENDING.value,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def my_verification(db: Session, user: User) -> AgronomistVerification | None:
    return db.execute(
        select(AgronomistVerification)
        .where(AgronomistVerification.user_id == user.id)
        .order_by(AgronomistVerification.created_at.desc())
        .limit(1)
    ).scalar_one_or_none()


def list_pending_for_admin(
    db: Session, page: int, page_size: int
) -> tuple[list[AgronomistVerification], int]:
    base = select(AgronomistVerification).where(
        AgronomistVerification.status == VerificationStatus.PENDING.value
    )
    total = db.execute(
        select(func.count()).select_from(base.subquery())
    ).scalar_one()
    rows = db.execute(
        base.order_by(AgronomistVerification.created_at.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).scalars().all()
    return rows, total


def _review(
    db: Session,
    admin: User,
    verification_id: uuid.UUID,
    new_status: VerificationStatus,
    notes: str | None,
) -> AgronomistVerification:
    record = db.get(AgronomistVerification, verification_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Verification not found"
        )
    if record.status != VerificationStatus.PENDING.value:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Verification is already {record.status}",
        )
    record.status = new_status.value
    record.review_notes = notes
    record.reviewed_by = admin.id
    record.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(record)
    return record


def approve(
    db: Session, admin: User, verification_id: uuid.UUID, notes: str | None
) -> AgronomistVerification:
    return _review(db, admin, verification_id, VerificationStatus.APPROVED, notes)


def reject(
    db: Session, admin: User, verification_id: uuid.UUID, notes: str | None
) -> AgronomistVerification:
    return _review(db, admin, verification_id, VerificationStatus.REJECTED, notes)
