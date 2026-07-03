from pydantic import BaseModel, ConfigDict, Field, model_validator, EmailStr

from typing import Optional
from datetime import date, time, datetime

from .models import AppointmentStatus, Dottore, Paziente, UserRole, Utente

class UtenteOut(BaseModel):                             # Le classi con "---Out" indicano che 'viaggiamo' dal backend --> frontend, output
                                                        # Quelle con "Crea---" frontend --> backend, input
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    ruolo: UserRole
    
    # Per i pazienti:

    data_di_nascita: Optional[date] = None      # Se il dato non viene inserito, sarà None di default
    telefono: Optional[str] = None
    codice_fiscale: Optional[str] = None

    # Per i dottori:

    id_specializzazione: Optional[int] = None
    licenza: Optional[str] = None
    biografia: Optional[str] = None

    @classmethod
    def from_user(cls, utente: Utente) -> "UtenteOut":
        info = {"id": utente.id, "email": utente.email, "full_name": utente.full_name, "ruolo": utente.ruolo }
        if isinstance(utente, Paziente):
            info.update( data_di_nascita = utente.data_di_nascita, telefono = utente.telefono, codice_fiscale = utente.codice_fiscale)
        elif isinstance (utente, Dottore):
            info.update( id_specializzazione= utente.id_specializzazione, licenza = utente.licenza, biografia = utente.biografia)  
        return cls (**info)      


class Persona(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str


class CreaPaziente(BaseModel):

    email: EmailStr
    password: str = Field(min_length=8)     #non hashed, stiamo ricevendo in input, l'hashing avverra' in security sempre
    full_name: str = Field(min_length=2)
    data_di_nascita: date
    telefono: str = Field(min_length=5)
    codice_fiscale: str = Field(min_length=16, max_length=16)


class CreaDottore(BaseModel):

    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=2)
    id_specializzazione: int 
    licenza: str
    biografia: str = ""

class SpecializzazioniOut(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int 
    nome: str
    descrizione: str

class DottoreOut(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    licenza: str
    biografia: str
    specializzazione: SpecializzazioniOut






class CreaDisponibilita(BaseModel):

    data: date
    orario_inizio: time
    orario_fine: time 
    durata: int = Field(default=30, ge=10, le=180)

    @model_validator(mode="after")                          # Pydantic fa il controllo DOPO che ha già validato tutti i campi
    def check_time_range(self) -> "CreaDisponibilita":
        if self.orario_fine <= self.orario_inizio:
            raise ValueError("L'orario della fine non puo' essere prima dell'orario iniziale")
        return self


class DisponibilitaOut(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    data: date
    orario_inizio: time
    orario_fine: time 
    prenotato: bool





class CreaAppuntamento(BaseModel):

    id_disponibilita: int
    motivo: str = Field(min_length= 3)




class AppuntamentoOut(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int 
    motivo: str
    status: AppointmentStatus
    note: str
    creazione: datetime
    paziente: Persona
    dottore: Persona
    disponibilita: DisponibilitaOut





class AppuntamentoStatusUpdate(BaseModel):

    status: AppointmentStatus



class Token(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    access_token: str
    token_type: str = "bearer"
    ruolo: UserRole