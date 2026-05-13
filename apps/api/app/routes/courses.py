import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.auth.dependencies import CurrentUser
from app.core.enums import CourseDifficulty, CourseStatus
from app.db.session import get_db
from app.schemas._pagination import Page
from app.schemas.course import (
    CourseCreate,
    CourseDetail,
    CourseSummary,
    EnrollmentResponse,
)
from app.services import course_service

router = APIRouter(prefix="/api/courses", tags=["courses"])


@router.get("", response_model=Page[CourseSummary])
def list_courses(
    db: Annotated[Session, Depends(get_db)],
    language: str | None = None,
    difficulty: CourseDifficulty | None = None,
    status_: Annotated[CourseStatus | None, Query(alias="status")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[CourseSummary]:
    items, total = course_service.list_courses(
        db,
        language=language,
        difficulty=difficulty,
        cstatus=status_,
        page=page,
        page_size=page_size,
    )
    return Page(items=items, total=total, page=page, page_size=page_size)


@router.post("", response_model=CourseDetail, status_code=status.HTTP_201_CREATED)
def create_course(
    payload: CourseCreate,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> CourseDetail:
    return course_service.create_course(db, user, payload)


@router.get("/{course_id}", response_model=CourseDetail)
def get_course(
    course_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
) -> CourseDetail:
    return course_service.get_course(db, course_id)


@router.post(
    "/{course_id}/enroll",
    response_model=EnrollmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def enroll(
    course_id: uuid.UUID,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> EnrollmentResponse:
    return course_service.enroll(db, user, course_id)
