from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session


from .. import models,schemas
from ..database import get_db
from ..dependencies import current_paziente, get_current_user, current_dottore
from ..services.appuntamento_service import AppuntamentoService

router = APIRouter(prefix="/api/appuntamenti", tags=["Appuntamenti"])

@router.post("", response_model= schemas.AppuntamentoOut, status_code=status.HTTP_201_CREATED, summary="Prenota una visita")
def crea_appuntamento(data: schemas.CreaAppuntamento, paziente: models.Paziente = Depends(current_paziente),db: Session = Depends(get_db)) -> schemas.AppuntamentoOut:
    try:
        aggiungi_appuntamento = AppuntamentoService(db).prenota(paziente, data)
    except ValueError as errore:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(errore)) from errore
    return aggiungi_appuntamento
    
@router.get("/me", response_model=list[schemas.AppuntamentoOut])
def lista_appuntamenti(utente: models.Utente = Depends(get_current_user),  db: Session = Depends(get_db)) -> list[schemas.AppuntamentoOut]:
    if isinstance(utente, models.Paziente):
        return AppuntamentoService(db).lista_per_pazienti(utente.id)
    if isinstance(utente, models.Dottore):
        return AppuntamentoService(db).lista_per_dottori(utente.id)


@router.patch("/{id_appuntamento}/annulla", response_model=schemas.AppuntamentoOut)
def annulla_appuntamento( id_appuntamento: int, utente: models.Utente = Depends(get_current_user), db: Session = Depends(get_db)) -> schemas.AppuntamentoOut:
    appuntamento = AppuntamentoService(db).get(id_appuntamento)
    if appuntamento is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Non esiste questo appuntamento")
     
    try:
        return AppuntamentoService(db).annulla(appuntamento, utente)
    except PermissionError as errore:
        raise HTTPException(status.HTTP_403_FORBIDDEN, str(errore)) from errore
    except ValueError as errore:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(errore)) from errore 
    
@router.patch("/{id_appuntamento}/status", response_model=schemas.AppuntamentoOut, summary="Cambio status (solo Dottore)")
def cambio_status(id_appuntamento: int, dati: schemas.AppuntamentoStatusUpdate, dottore: models.Dottore = Depends(current_dottore), db: Session = Depends(get_db)) -> schemas.AppuntamentoOut:
    appuntamento = AppuntamentoService(db).get(id_appuntamento)
    if appuntamento is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Non esiste questo appuntamento")
    
    try: 
        return AppuntamentoService(db).update_status(appuntamento, dottore, dati.status)
    except PermissionError as errore:
        raise HTTPException(status.HTTP_403_FORBIDDEN, str(errore)) from errore

   

