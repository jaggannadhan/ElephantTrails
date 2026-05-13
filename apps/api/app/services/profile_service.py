from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.enums import UserRole, VerificationStatus
from app.models.profile import Profile
from app.models.user import User
from app.models.verification import AgronomistVerification
from app.schemas.user import (
    AgronomistDirectoryItem,
    ProfilePayload,
    UserMeResponse,
    UserMeUpdate,
    UserPublicResponse,
    UserSummary,
)
from app.services.permissions import is_verified_agronomist


def _profile_payload(profile: Profile | None) -> ProfilePayload | None:
    if profile is None:
        return None
    return ProfilePayload.model_validate(profile)


def me_response(db: Session, user: User) -> UserMeResponse:
    return UserMeResponse(
        id=user.id,
        email=user.email,
        name=user.name,
        role=UserRole(user.role),
        preferred_language=user.preferred_language,
        is_active=user.is_active,
        created_at=user.created_at,
        is_verified_agronomist=is_verified_agronomist(db, user),
        profile=_profile_payload(user.profile),
    )


def public_response(db: Session, user: User) -> UserPublicResponse:
    return UserPublicResponse(
        id=user.id,
        name=user.name,
        role=UserRole(user.role),
        is_verified_agronomist=is_verified_agronomist(db, user),
        profile=_profile_payload(user.profile),
    )


def user_summary(db: Session, user: User) -> UserSummary:
    return UserSummary(
        id=user.id,
        name=user.name,
        role=UserRole(user.role),
        is_verified_agronomist=is_verified_agronomist(db, user),
    )


def update_me(db: Session, user: User, payload: UserMeUpdate) -> User:
    data = payload.model_dump(exclude_unset=True)
    if "name" in data:
        user.name = data["name"]
    if "role" in data and data["role"] is not None:
        # Self-service role change: users may freely re-pick within the
        # non-admin set. ADMIN can only be granted server-side, never via
        # this endpoint.
        new_role = UserRole(data["role"])
        if new_role == UserRole.ADMIN or user.role == UserRole.ADMIN.value:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="ADMIN role cannot be changed via this endpoint",
            )
        user.role = new_role.value
    if "preferred_language" in data:
        user.preferred_language = data["preferred_language"]
    if "profile" in data:
        profile_data = data["profile"] or {}
        if user.profile is None:
            user.profile = Profile(user_id=user.id)
            db.add(user.profile)
        for field, value in profile_data.items():
            setattr(user.profile, field, value)
    db.commit()
    db.refresh(user)
    return user


def list_agronomists(
    db: Session, district: str | None, page: int, page_size: int
) -> tuple[list[AgronomistDirectoryItem], int]:
    base = (
        select(User)
        .join(AgronomistVerification, AgronomistVerification.user_id == User.id)
        .outerjoin(Profile, Profile.user_id == User.id)
        .where(User.role == UserRole.AGRONOMIST.value)
        .where(User.is_active.is_(True))
        .where(AgronomistVerification.status == VerificationStatus.APPROVED.value)
    )
    if district:
        base = base.where(Profile.district == district)

    total = db.execute(
        select(func.count()).select_from(base.subquery())
    ).scalar_one()

    rows = db.execute(
        base.order_by(User.name)
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).scalars().unique().all()

    items = [
        AgronomistDirectoryItem(
            id=u.id,
            name=u.name,
            bio=u.profile.bio if u.profile else None,
            district=u.profile.district if u.profile else None,
            city=u.profile.city if u.profile else None,
            expertise_tags=u.profile.expertise_tags if u.profile else [],
            crops_interested=u.profile.crops_interested if u.profile else [],
        )
        for u in rows
    ]
    return items, total
