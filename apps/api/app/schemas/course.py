import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import CourseDifficulty, CourseStatus
from app.schemas.user import UserSummary


class LessonInput(BaseModel):
    title_en: str = Field(min_length=1, max_length=300)
    title_ta: str | None = Field(default=None, max_length=300)
    content_en: str | None = Field(default=None, max_length=40000)
    content_ta: str | None = Field(default=None, max_length=40000)
    order_index: int = Field(default=0, ge=0, le=10000)


class LessonResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    course_id: uuid.UUID
    title_en: str
    title_ta: str | None
    content_en: str | None
    content_ta: str | None
    order_index: int
    created_at: datetime
    updated_at: datetime


class CourseCreate(BaseModel):
    title_en: str = Field(min_length=1, max_length=300)
    title_ta: str | None = Field(default=None, max_length=300)
    description: str | None = Field(default=None, max_length=8000)
    difficulty: CourseDifficulty = CourseDifficulty.BEGINNER
    language: str = Field(default="en", pattern=r"^(en|ta)$")
    status: CourseStatus = CourseStatus.DRAFT
    lessons: list[LessonInput] = []


class CourseSummary(BaseModel):
    id: uuid.UUID
    title_en: str
    title_ta: str | None
    description: str | None
    difficulty: CourseDifficulty
    language: str
    status: CourseStatus
    creator: UserSummary
    lesson_count: int
    created_at: datetime
    updated_at: datetime


class CourseDetail(CourseSummary):
    lessons: list[LessonResponse]


class EnrollmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    course_id: uuid.UUID
    progress_percent: int
    completed_at: datetime | None
    created_at: datetime


class EnrollmentProgressUpdate(BaseModel):
    progress_percent: int = Field(ge=0, le=100)
