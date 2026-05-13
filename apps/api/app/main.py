from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routes import (
    activities,
    admin,
    answers,
    auth,
    courses,
    crops,
    enrollments,
    entries,
    moderation,
    posts,
    questions,
    trails,
    users,
    verifications,
)

app = FastAPI(
    title=settings.APP_NAME,
    description="Tamil Nadu-first verified agronomy knowledge network — backend",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(verifications.router)
app.include_router(crops.router)
app.include_router(trails.router)
app.include_router(posts.router)
app.include_router(questions.router)
app.include_router(answers.router)
app.include_router(courses.router)
app.include_router(enrollments.router)
app.include_router(moderation.router)
app.include_router(activities.router)
app.include_router(entries.router)
app.include_router(admin.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
