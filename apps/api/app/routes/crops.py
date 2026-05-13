from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.crop import Crop
from app.schemas.crop import CropResponse

router = APIRouter(prefix="/api/crops", tags=["crops"])


@router.get("", response_model=list[CropResponse])
def list_crops(db: Annotated[Session, Depends(get_db)]) -> list[CropResponse]:
    rows = db.execute(select(Crop).order_by(Crop.name_en)).scalars().all()
    return [CropResponse.model_validate(c) for c in rows]
