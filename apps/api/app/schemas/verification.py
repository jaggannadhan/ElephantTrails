import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import VerificationStatus


class VerificationCreate(BaseModel):
    qualification_title: str = Field(min_length=1, max_length=200)
    institution: str = Field(min_length=1, max_length=200)
    years_of_experience: int = Field(ge=0, le=80)
    document_url: str | None = Field(default=None, max_length=2000)


class VerificationReviewRequest(BaseModel):
    review_notes: str | None = Field(default=None, max_length=2000)


class VerificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    qualification_title: str | None
    institution: str | None
    years_of_experience: int | None
    document_url: str | None
    status: VerificationStatus
    review_notes: str | None
    reviewed_by: uuid.UUID | None
    reviewed_at: datetime | None
    created_at: datetime
