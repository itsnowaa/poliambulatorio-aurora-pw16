from __future__ import annotations

import enum
from .database import Base

from datetime import date, datetime, time

from sqlalchemy import String, Enum, ForeignKey, UniqueConstraint, Text, Date, DateTime, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func



class UserRole(str, enum.Enum):

    PAZIENTE = "paziente"
    DOTTORE = "dottore"


class AppointmentStatus(str, enum.Enum):

    ATTESA = "in attesa"
    CONFERMATO = "confermato"
    ANNULLATO = "annullato"
    COMPLETATO = "completato"



class Utente(Base):     

    __tablename__= "utenti"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))   # l'hash della password avviene in security
    full_name: Mapped[str] = mapped_column(String(120))
    ruolo: Mapped[str] = mapped_column(String(20))
    creazione: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    __mapper_args__ = {
        "polymorphic_identity": "utente",
        "polymorphic_on": "ruolo"       #controlla la colonna "ruolo" per capire che sottoclasse sia: paziente o dottore
    }

    def verify_password(self, plain_password: str) -> bool:
        from .security import verify_password

        return verify_password(plain_password, self.hashed_password)



#le due sottoclassi: paziente, dottore

class Paziente(Utente):

    __tablename__ = "pazienti"

    id: Mapped[int] = mapped_column(ForeignKey("utenti.id"), primary_key=True)
    data_di_nascita: Mapped[date] = mapped_column(Date)
    telefono: Mapped[str] = mapped_column(String(30))
    codice_fiscale: Mapped[str] = mapped_column(String(16), unique=True, index=True)

    appuntamenti: Mapped[list["Appuntamento"]] = relationship(
        back_populates="paziente", cascade="all, delete-orphan"
    )

    __mapper_args__ = {
        "polymorphic_identity": UserRole.PAZIENTE.value
    }




class Dottore(Utente):

    __tablename__ = "dottori"

    id: Mapped[int] = mapped_column(ForeignKey("utenti.id"), primary_key=True)
    id_specializzazione: Mapped[int] = mapped_column(ForeignKey("specializzazioni.id"))
    licenza: Mapped[str] = mapped_column(String(50))
    biografia: Mapped[str] = mapped_column(Text, default="")

    specializzazione: Mapped["Specializzazione"] = relationship(back_populates="dottori")


    disponibilita: Mapped[list["Disponibilita"]] = relationship(
        back_populates="dottore", cascade="all, delete-orphan"
    )
    appuntamenti: Mapped[list["Appuntamento"]] = relationship(
        back_populates="dottore", cascade="all, delete-orphan"
    )

    __mapper_args__ = {
        "polymorphic_identity": UserRole.DOTTORE.value
    }




class Specializzazione(Base):

    __tablename__ = "specializzazioni"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100), unique=True)
    descrizione: Mapped[str] = mapped_column(Text, default="")

    dottori: Mapped[list["Dottore"]] = relationship(back_populates="specializzazione")


class Disponibilita(Base):

    __tablename__ = "disponibilita"

    id: Mapped[int] = mapped_column(primary_key=True)
    id_dottore: Mapped[int] = mapped_column(ForeignKey("dottori.id"))
    data: Mapped[date] = mapped_column(Date)
    orario_inizio: Mapped[time] = mapped_column(Time)
    orario_fine: Mapped[time] = mapped_column(Time)
    prenotato: Mapped[bool] = mapped_column(default=False, nullable=False)

    dottore: Mapped["Dottore"] = relationship(back_populates="disponibilita")
    appuntamento: Mapped["Appuntamento | None"] = relationship(
        back_populates="disponibilita", uselist=False               #cosi non restituisce una lista ma un singolo appuntamento
    )

class Appuntamento(Base):

    __tablename__ = "appuntamenti"
    __table_args__ = (UniqueConstraint("id_disponibilita"),)        #Sqlalchemy si aspetta di ricevere una tupla, altrimenti TypeError

    id: Mapped[int] = mapped_column(primary_key=True)
    id_paziente: Mapped[int] = mapped_column(ForeignKey("pazienti.id"))
    id_dottore: Mapped[int] = mapped_column(ForeignKey("dottori.id"))
    id_disponibilita: Mapped[int] = mapped_column(ForeignKey("disponibilita.id"))

    motivo: Mapped[str] = mapped_column(String(255))

    status: Mapped[AppointmentStatus] = mapped_column(Enum(AppointmentStatus), default=AppointmentStatus.ATTESA)
    note: Mapped[str] = mapped_column(Text, default="")

    creazione: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    paziente: Mapped["Paziente"] = relationship(back_populates="appuntamenti")
    dottore: Mapped["Dottore"] = relationship(back_populates="appuntamenti")
    disponibilita: Mapped["Disponibilita"] = relationship(back_populates="appuntamento")


    def annulla(self) -> None:
        self.status = AppointmentStatus.ANNULLATO
        if self.disponibilita is not None:
            self.disponibilita.prenotato = False
        if self.status == AppointmentStatus.COMPLETATO:
            raise ValueError(
                "Non è possibile annullare un appuntamento completato."
    )
    
