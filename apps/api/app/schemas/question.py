import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import QuestionStatus, QuestionUrgency
from app.schemas.crop import CropResponse
from app.schemas.user import UserSummary


class _TrailRef(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    name_en: str


class QuestionCreate(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    description: str = Field(min_length=1, max_length=20000)
    crop_id: uuid.UUID | None = None
    district: str | None = Field(default=None, max_length=100)
    trail_id: uuid.UUID | None = None
    urgency: QuestionUrgency = QuestionUrgency.NORMAL


class QuestionSummary(BaseModel):
    id: uuid.UUID
    title: str
    description: str
    district: str | None
    urgency: QuestionUrgency
    status: QuestionStatus
    author: UserSummary
    crop: CropResponse | None
    trail: _TrailRef | None
    answer_count: int
    created_at: datetime
    updated_at: datetime


class AnswerCreate(BaseModel):
    content: str = Field(min_length=1, max_length=20000)


class AnswerResponse(BaseModel):
    id: uuid.UUID
    question_id: uuid.UUID
    content: str
    is_expert_answer: bool
    is_verified: bool
    verified_by: uuid.UUID | None
    verified_at: datetime | None
    author: UserSummary
    created_at: datetime
    updated_at: datetime


class QuestionDetail(QuestionSummary):
    answers: list[AnswerResponse]
