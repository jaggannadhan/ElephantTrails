from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.google_oauth import GoogleClaims
from app.auth.security import hash_password, verify_password
from app.core.enums import UserRole
from app.models.user import User
from app.schemas.auth import GoogleAuthRequest, LoginRequest, RegisterRequest


def register_user(db: Session, payload: RegisterRequest) -> User:
    existing = db.execute(
        select(User).where(User.email == payload.email)
    ).scalar_one_or_none()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )

    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        name=payload.name,
        role=payload.role.value,
        preferred_language=payload.preferred_language,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, payload: LoginRequest) -> User:
    user = db.execute(
        select(User).where(User.email == payload.email)
    ).scalar_one_or_none()
    if (
        user is None
        or user.password_hash is None
        or not verify_password(payload.password, user.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive",
        )
    return user


def upsert_google_user(
    db: Session, claims: GoogleClaims, payload: GoogleAuthRequest
) -> User:
    """Resolve a Google sign-in to a User row.

    Resolution order:
      1. Existing user by google_sub  -> return as-is.
      2. Existing user by email       -> link by setting google_sub.
      3. New user                     -> create with role=ENTHUSIAST.
    """
    user = db.execute(
        select(User).where(User.google_sub == claims.sub)
    ).scalar_one_or_none()

    if user is None:
        user = db.execute(
            select(User).where(User.email == claims.email)
        ).scalar_one_or_none()
        if user is not None:
            user.google_sub = claims.sub
        else:
            user = User(
                email=claims.email,
                password_hash=None,
                google_sub=claims.sub,
                name=claims.name or claims.email.split("@", 1)[0],
                role=UserRole.SUSTAINABLE_LIVING_ENTHUSIAST.value,
                preferred_language=payload.preferred_language,
                is_active=True,
            )
            db.add(user)

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive",
        )

    db.commit()
    db.refresh(user)
    return user
