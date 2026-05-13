import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import FlagContentType, ModerationStatus


class FlagCreate(BaseModel):
    content_type: FlagContentType
    content_id: uuid.UUID
    reason: str = Field(min_length=1, max_length=2000)


class FlagResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    content_type: FlagContentType
    content_id: uuid.UUID
    reported_by: uuid.UUID
    reason: str
    status: ModerationStatus
    reviewed_by: uuid.UUID | None
    created_at: datetime
    updated_at: datetime


class FlagResolveRequest(BaseModel):
    new_status: ModerationStatus = ModerationStatus.RESOLVED
