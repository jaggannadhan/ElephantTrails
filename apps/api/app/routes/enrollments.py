import uuid
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.dependencies import CurrentUser
from app.db.session import get_db
from app.schemas.course import EnrollmentProgressUpdate, EnrollmentResponse
from app.services import course_service

router = APIRouter(prefix="/api/enrollments", tags=["enrollments"])


@router.patch("/{enrollment_id}/progress", response_model=EnrollmentResponse)
def update_progress(
    enrollment_id: uuid.UUID,
    payload: EnrollmentProgressUpdate,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
) -> EnrollmentResponse:
    return course_service.update_progress(db, user, enrollment_id, payload)
