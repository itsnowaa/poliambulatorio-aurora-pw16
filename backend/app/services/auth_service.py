# Gestione della registrazione, login e profilo utente

from __future__ import annotations

from typing import Optional

from sqlalchemy.orm import Session

from .. import models, schemas 
from ..security import hash_password, create_access_token

class AuthService:

    def __init__(self, db: Session) -> None:
        self.db = db

    def authenticate(self, email: str, password: str) -> Optional[models.Utente]:
        utente = self.db.query(models.Utente).filter(models.Utente.email == email).first()
        if utente is None or not utente.verify_password(password):
            return None
        return utente


    def _email_uguali(self, email: str) -> bool:
        return self.db.query(models.Utente).filter(models.Utente.email == email).first() is not None

    def _cf_uguali(self, codice_fiscale) -> bool:
        return self.db.query(models.Paziente).filter(models.Paziente.codice_fiscale == codice_fiscale).first() is not None


    def registra_pazienti(self, data: schemas.CreaPaziente) -> models.Paziente:
        if self._email_uguali(data.email):
            raise ValueError("Email già registrata")
        
        if self._cf_uguali(data.codice_fiscale):
            raise ValueError("Codice fiscale già registrato")
        
        paziente = models.Paziente(

            email = data.email,
            hashed_password = hash_password(data.password),
            full_name = data.full_name,
            data_di_nascita = data.data_di_nascita,
            telefono = data.telefono,
            codice_fiscale = data.codice_fiscale,
        )

        self.db.add(paziente)
        self.db.commit()
        self.db.refresh(paziente)
        return paziente
    


    def registra_dottori(self, data: schemas.CreaDottore) -> models.Dottore:
        if self._email_uguali(data.email):
            raise ValueError("Email già registrata")
        
        dottore = models.Dottore(

            email = data.email,
            hashed_password = hash_password(data.password),
            full_name = data.full_name,
            id_specializzazione = data.id_specializzazione,
            licenza = data.licenza,
            biografia = data.biografia,
        )

        self.db.add(dottore)
        self.db.commit()
        self.db.refresh(dottore)
        return dottore
    
    @staticmethod
    def create_token_for(utente: models.Utente) -> schemas.Token:
        token = create_access_token(data={"sub": str(utente.id), "ruolo": utente.ruolo})
        return schemas.Token(access_token=token, ruolo=models.UserRole(utente.ruolo))
