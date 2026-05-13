from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.enums import UserRole, VerificationStatus
from app.models.user import User
from app.models.verification import AgronomistVerification


def is_verified_agronomist(db: Session, user: User) -> bool:
    if user.role != UserRole.AGRONOMIST.value:
        return False
    status = db.execute(
        select(AgronomistVerification.status)
        .where(AgronomistVerification.user_id == user.id)
        .where(AgronomistVerification.status == VerificationStatus.APPROVED.value)
        .limit(1)
    ).scalar_one_or_none()
    return status == VerificationStatus.APPROVED.value


def can_verify_answers(db: Session, user: User) -> bool:
    return user.role == UserRole.ADMIN.value or is_verified_agronomist(db, user)
