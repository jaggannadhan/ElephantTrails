from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models._mixins import CreatedAtMixin, UUIDPKMixin


class Crop(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "crops"

    name_en: Mapped[str] = mapped_column(String, nullable=False, unique=True, index=True)
    name_ta: Mapped[str | None] = mapped_column(String, nullable=True)
    category: Mapped[str | None] = mapped_column(String, nullable=True)
