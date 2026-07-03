from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from datetime import date
from .. import models,schemas
from ..database import get_db
from ..dependencies import current_dottore
from ..services.dottore_service import DottoreService

router = APIRouter(prefix="/api/dottori", tags=["Dottori"])

@router.get("", response_model=list[schemas.DottoreOut])
def lista_dottori(id_specializzazione: int | None = None, db: Session = Depends(get_db)) -> list[schemas.DottoreOut]:
    return DottoreService(db).lista_dottori(id_specializzazione)

@router.get("/{id_dottore}", response_model=schemas.DottoreOut)
def dottore_id(id_dottore: int, db: Session = Depends(get_db)) -> schemas.DottoreOut:
    dottore = DottoreService(db).get_dottore(id_dottore)
    if dottore is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Il dottore cercato non c'è")
    return dottore

@router.get("/{id_dottore}/disponibilita", response_model=list[schemas.DisponibilitaOut])
def lista_disponibilita_dottore(id_dottore: int, data: date | None = None, db: Session = Depends(get_db)) -> list[schemas.DisponibilitaOut]:
    dottore = DottoreService(db).get_dottore(id_dottore)
    if dottore is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Il dottore cercato non c'è")
    
    return DottoreService(db).lista_disponibilita(id_dottore, data)

@router.post("/me/disponibilita", response_model=list[schemas.DisponibilitaOut], status_code=status.HTTP_201_CREATED)
def crea_disponibilita(data: schemas.CreaDisponibilita, dottore: models.Dottore = Depends(current_dottore), db: Session = Depends(get_db)) -> list[schemas.DisponibilitaOut]:
    try:
        aggiungi_disponibilita = DottoreService(db).add_disponibilita(dottore, data)
    except ValueError as errore:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(errore)) from errore
    return aggiungi_disponibilita
        

    


    
