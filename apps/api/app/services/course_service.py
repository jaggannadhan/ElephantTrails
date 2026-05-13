import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.enums import (
    CourseDifficulty,
    CourseStatus,
    UserRole,
)
from app.models.course import Course, Enrollment, Lesson
from app.models.user import User
from app.schemas.course import (
    CourseCreate,
    CourseDetail,
    CourseSummary,
    EnrollmentProgressUpdate,
    EnrollmentResponse,
    LessonResponse,
)
from app.services.permissions import is_verified_agronomist
from app.services.profile_service import user_summary


def _lesson_count(db: Session, course_id: uuid.UUID) -> int:
    return db.execute(
        select(func.count(Lesson.id)).where(Lesson.course_id == course_id)
    ).scalar_one()


def _course_summary(db: Session, course: Course) -> CourseSummary:
    return CourseSummary(
        id=course.id,
        title_en=course.title_en,
        title_ta=course.title_ta,
        description=course.description,
        difficulty=CourseDifficulty(course.difficulty),
        language=course.language,
        status=CourseStatus(course.status),
        creator=user_summary(db, course.creator),
        lesson_count=_lesson_count(db, course.id),
        created_at=course.created_at,
        updated_at=course.updated_at,
    )


def list_courses(
    db: Session,
    *,
    language: str | None,
    difficulty: CourseDifficulty | None,
    cstatus: CourseStatus | None,
    page: int,
    page_size: int,
) -> tuple[list[CourseSummary], int]:
    base = select(Course).options(selectinload(Course.creator))
    if language:
        base = base.where(Course.language == language)
    if difficulty:
        base = base.where(Course.difficulty == difficulty.value)
    if cstatus:
        base = base.where(Course.status == cstatus.value)

    total = db.execute(
        select(func.count()).select_from(base.subquery())
    ).scalar_one()
    rows = db.execute(
        base.order_by(Course.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).scalars().all()
    return [_course_summary(db, c) for c in rows], total


def get_course(db: Session, course_id: uuid.UUID) -> CourseDetail:
    course = db.get(Course, course_id)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Course not found"
        )
    summary = _course_summary(db, course)
    lessons = db.execute(
        select(Lesson)
        .where(Lesson.course_id == course_id)
        .order_by(Lesson.order_index.asc(), Lesson.created_at.asc())
    ).scalars().all()
    return CourseDetail(
        **summary.model_dump(),
        lessons=[LessonResponse.model_validate(le) for le in lessons],
    )


def create_course(
    db: Session, user: User, payload: CourseCreate
) -> CourseDetail:
    if user.role != UserRole.ADMIN.value and not is_verified_agronomist(db, user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins or verified agronomists can create courses",
        )
    course = Course(
        title_en=payload.title_en,
        title_ta=payload.title_ta,
        description=payload.description,
        created_by=user.id,
        difficulty=payload.difficulty.value,
        language=payload.language,
        status=payload.status.value,
    )
    db.add(course)
    db.flush()
    for lesson_in in payload.lessons:
        db.add(
            Lesson(
                course_id=course.id,
                title_en=lesson_in.title_en,
                title_ta=lesson_in.title_ta,
                content_en=lesson_in.content_en,
                content_ta=lesson_in.content_ta,
                order_index=lesson_in.order_index,
            )
        )
    db.commit()
    db.refresh(course)
    return get_course(db, course.id)


def enroll(
    db: Session, user: User, course_id: uuid.UUID
) -> EnrollmentResponse:
    course = db.get(Course, course_id)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Course not found"
        )
    if course.status != CourseStatus.PUBLISHED.value:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Course is not published",
        )
    existing = db.execute(
        select(Enrollment)
        .where(Enrollment.user_id == user.id)
        .where(Enrollment.course_id == course_id)
    ).scalar_one_or_none()
    if existing is not None:
        return EnrollmentResponse.model_validate(existing)
    enrollment = Enrollment(
        user_id=user.id,
        course_id=course_id,
        progress_percent=0,
    )
    db.add(enrollment)
    db.commit()
    db.refresh(enrollment)
    return EnrollmentResponse.model_validate(enrollment)


def update_progress(
    db: Session,
    user: User,
    enrollment_id: uuid.UUID,
    payload: EnrollmentProgressUpdate,
) -> EnrollmentResponse:
    enrollment = db.get(Enrollment, enrollment_id)
    if enrollment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Enrollment not found"
        )
    if enrollment.user_id != user.id and user.role != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Not your enrollment"
        )
    if payload.progress_percent < enrollment.progress_percent:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="progress_percent must not decrease",
        )
    enrollment.progress_percent = payload.progress_percent
    if payload.progress_percent == 100 and enrollment.completed_at is None:
        enrollment.completed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(enrollment)
    return EnrollmentResponse.model_validate(enrollment)
