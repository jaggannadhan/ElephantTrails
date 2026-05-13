from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    APP_NAME: str = "Elephant Trails API"
    DEBUG: bool = False

    DATABASE_URL: str = (
        "postgresql+psycopg://elephant:elephant@localhost:5432/elephant_trails"
    )

    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 10080

    CORS_ORIGINS: str = "http://localhost:3002"

    # Google OAuth 2.0 Web client ID. Required for POST /api/auth/google.
    # Leave empty to disable the Google sign-in endpoint (returns 503).
    GOOGLE_OAUTH_CLIENT_ID: str = ""

    # Trade-off explorer agent reviewer is deferred for v1.
    # When enabled, ActivityEntry submissions transition through PENDING agent review
    # before publication; until then, entries publish immediately with status BYPASSED.
    ENABLE_AGENT_REVIEW: bool = False

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
