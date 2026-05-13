import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import UserRole


class UserSummary(BaseModel):
    """Compact author/creator reference embedded in lists."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    role: UserRole
    is_verified_agronomist: bool = False


class ProfilePayload(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    bio: str | None = None
    profile_image_url: str | None = None
    district: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    expertise_tags: list[str] = []
    crops_interested: list[str] = []


class UserPublicResponse(BaseModel):
    id: uuid.UUID
    name: str
    role: UserRole
    is_verified_agronomist: bool
    profile: ProfilePayload | None = None


class UserMeResponse(BaseModel):
    id: uuid.UUID
    email: str
    name: str
    role: UserRole
    preferred_language: str
    is_active: bool
    created_at: datetime
    is_verified_agronomist: bool
    profile: ProfilePayload | None = None


class ProfileUpdate(BaseModel):
    bio: str | None = None
    profile_image_url: str | None = None
    district: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    expertise_tags: list[str] | None = None
    crops_interested: list[str] | None = None


class UserMeUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    role: UserRole | None = None
    preferred_language: str | None = Field(default=None, pattern=r"^(en|ta)$")
    profile: ProfileUpdate | None = None


class AgronomistDirectoryItem(BaseModel):
    id: uuid.UUID
    name: str
    bio: str | None = None
    district: str | None = None
    city: str | None = None
    expertise_tags: list[str] = []
    crops_interested: list[str] = []
    is_verified_agronomist: bool = True
