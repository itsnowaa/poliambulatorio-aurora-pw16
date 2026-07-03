# Endpoint per registrazione, login e autenticazione utente

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from .. import models,schemas
from ..database import get_db
from ..dependencies import get_current_user
from ..services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["Autenticazione"])

@router.post("/login", response_model=schemas.Token)
def login(dati_form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)) -> schemas.Token:
    utente = AuthService(db).authenticate(dati_form.username, dati_form.password)   #il campo "username" si riferisce alla mail, è una limitazione di OAuth2PasswordRequestForm
    if utente is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Email o password non corretti", headers={"WWW-Authenticate": "Bearer"},)
    # OAuth2PasswordRequestForm fa in modo che /api/auth/login accetti "application/x-www-form-urlencoded" con campi "username"/"password"

    return AuthService.create_token_for(utente)



@router.post("/registra/paziente", response_model=schemas.UtenteOut, status_code=status.HTTP_201_CREATED)
def registra_paziente(dati: schemas.CreaPaziente, db: Session = Depends(get_db)) -> schemas.UtenteOut:
    try:
        paziente = AuthService(db).registra_pazienti(dati)
    except ValueError as errore:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(errore)) from errore
    return schemas.UtenteOut.from_user(paziente)

@router.post("/registra/dottore", response_model=schemas.UtenteOut, status_code=status.HTTP_201_CREATED)
def registra_dottore(dati: schemas.CreaDottore, db: Session = Depends(get_db)) -> schemas.UtenteOut:
    try:
        dottore = AuthService(db).registra_dottori(dati)
    except ValueError as errore:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(errore)) from errore
    return schemas.UtenteOut.from_user(dottore)



@router.get("/me", response_model=schemas.UtenteOut)
def utente_attuale(utente_in_uso: models.Utente = Depends(get_current_user)) -> schemas.UtenteOut:
    return schemas.UtenteOut.from_user(utente_in_uso)
