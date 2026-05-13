from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.auth.dependencies import CurrentUser
from app.auth.google_oauth import verify_google_id_token
from app.auth.tokens import create_access_token
from app.db.session import get_db
from app.schemas.auth import (
    AuthResponse,
    GoogleAuthRequest,
    LoginRequest,
    RegisterRequest,
)
from app.schemas.user import UserMeResponse
from app.services.auth_service import (
    authenticate_user,
    register_user,
    upsert_google_user,
)
from app.services.profile_service import me_response

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    db: Annotated[Session, Depends(get_db)],
) -> AuthResponse:
    user = register_user(db, payload)
    token = create_access_token(user.id)
    return AuthResponse(access_token=token, user=me_response(db, user))


@router.post("/login", response_model=AuthResponse)
def login(
    payload: LoginRequest,
    db: Annotated[Session, Depends(get_db)],
) -> AuthResponse:
    user = authenticate_user(db, payload)
    token = create_access_token(user.id)
    return AuthResponse(access_token=token, user=me_response(db, user))


@router.post("/google", response_model=AuthResponse)
def google_signin(
    payload: GoogleAuthRequest,
    db: Annotated[Session, Depends(get_db)],
) -> AuthResponse:
    claims = verify_google_id_token(payload.credential)
    user = upsert_google_user(db, claims, payload)
    token = create_access_token(user.id)
    return AuthResponse(access_token=token, user=me_response(db, user))


@router.get("/me", response_model=UserMeResponse)
def me(
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> UserMeResponse:
    return me_response(db, user)
