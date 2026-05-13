import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import PostContentType, TrustLabel
from app.schemas.crop import CropResponse
from app.schemas.user import UserSummary


class PostCreate(BaseModel):
    title: str | None = Field(default=None, max_length=300)
    content: str = Field(min_length=1, max_length=20000)
    content_type: PostContentType = PostContentType.INSIGHT
    trail_id: uuid.UUID | None = None
    crop_id: uuid.UUID | None = None
    district: str | None = Field(default=None, max_length=100)


class PostUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=300)
    content: str | None = Field(default=None, min_length=1, max_length=20000)
    content_type: PostContentType | None = None
    trail_id: uuid.UUID | None = None
    crop_id: uuid.UUID | None = None
    district: str | None = Field(default=None, max_length=100)


class _TrailRef(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    name_en: str


class PostResponse(BaseModel):
    id: uuid.UUID
    title: str | None
    content: str
    content_type: PostContentType
    trust_label: TrustLabel
    district: str | None
    author: UserSummary
    trail: _TrailRef | None
    crop: CropResponse | None
    created_at: datetime
    updated_at: datetime


class CommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=4000)


class CommentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    post_id: uuid.UUID
    content: str
    author: UserSummary
    created_at: datetime
