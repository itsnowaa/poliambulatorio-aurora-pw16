# file che gestisce chi sta facendo la richiesta e se ha il permesso di fare quello che sta chiedendo

from __future__ import annotations

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from . import models
from .database import get_db
from .security import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")

def get_current_user(
        
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),   
    
) -> models.Utente:
    
    credenziali_errate = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token non valido o scaduto",
        headers={"WWW-Authenticate": "Bearer"},
    )
    

    payload = decode_access_token(token)        # un JWT è composto da "header.payload.signature", dove payload contiene i claim (dichiarati in auth_service.py)
    if payload is None or payload.get("sub") is None:
        raise credenziali_errate
    

    utente = db.get(models.Utente, int(payload["sub"])) # dato che in models abbiamo "polymorphic_on": "ruolo", sappiamo gia' se l'utente è paziente o dottore
    
    if utente is None:      # controllo se token valido, ma utente cancellato nel frattempo dal database
        raise credenziali_errate
    return utente



# certi endpoint accessibili SOLO ai pazienti (prenotare) o ai dottori (mettere la propria disponibilita')

def current_paziente(
    
    utente: models.Utente = Depends(get_current_user)

) -> models.Paziente:

    if not isinstance(utente, models.Paziente):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Operazione riservata ai pazienti")
    
    return utente


def current_dottore(
    
    utente: models.Utente = Depends(get_current_user)
    
) -> models.Dottore:

    if not isinstance(utente, models.Dottore):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Operazione riservata ai dottori")  
    return utente