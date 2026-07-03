from __future__ import annotations 

from fastapi import Depends, APIRouter
from sqlalchemy.orm import Session

from .. import schemas
from ..database import get_db
from ..services.dottore_service import DottoreService

router = APIRouter(prefix="/api/specializzazioni", tags=["Specializzazioni"])

@router.get("", response_model=list[schemas.SpecializzazioniOut])
def lista_specializzazioni(db: Session = Depends(get_db)) -> list[schemas.SpecializzazioniOut]:
    return DottoreService(db).lista_specializzazioni()