from pydantic import BaseModel, Field

from app.core.enums import UserRole
from app.schemas._types import EmailField
from app.schemas.user import UserMeResponse


class RegisterRequest(BaseModel):
    email: EmailField
    password: str = Field(min_length=8, max_length=128)
    name: str = Field(min_length=1, max_length=200)
    role: UserRole = UserRole.SUSTAINABLE_LIVING_ENTHUSIAST
    preferred_language: str = Field(default="en", pattern=r"^(en|ta)$")


class LoginRequest(BaseModel):
    email: EmailField
    password: str = Field(min_length=1, max_length=128)


class GoogleAuthRequest(BaseModel):
    credential: str = Field(min_length=1)
    preferred_language: str = Field(default="en", pattern=r"^(en|ta)$")


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserMeResponse
