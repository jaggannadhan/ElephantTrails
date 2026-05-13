import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import TrailType
from app.schemas.crop import CropResponse
from app.schemas.user import UserSummary


class TrailCreate(BaseModel):
    name_en: str = Field(min_length=1, max_length=200)
    name_ta: str | None = Field(default=None, max_length=200)
    description: str | None = Field(default=None, max_length=4000)
    trail_type: TrailType
    district: str | None = Field(default=None, max_length=100)
    crop_id: uuid.UUID | None = None


class TrailSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name_en: str
    name_ta: str | None
    trail_type: TrailType
    district: str | None
    description: str | None
    created_at: datetime


class TrailDetail(BaseModel):
    id: uuid.UUID
    name_en: str
    name_ta: str | None
    description: str | None
    trail_type: TrailType
    district: str | None
    crop: CropResponse | None
    creator: UserSummary
    member_count: int
    created_at: datetime
    updated_at: datetime


class TrailMembershipResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    trail_id: uuid.UUID
    user_id: uuid.UUID
    member_role: str
    created_at: datetime
