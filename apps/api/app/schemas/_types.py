import re
from typing import Annotated

from pydantic import AfterValidator

_EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def _validate_email(value: str) -> str:
    normalized = value.strip().lower()
    if not _EMAIL_RE.match(normalized):
        raise ValueError("invalid email format")
    if len(normalized) > 254:
        raise ValueError("email too long")
    return normalized


EmailField = Annotated[str, AfterValidator(_validate_email)]
