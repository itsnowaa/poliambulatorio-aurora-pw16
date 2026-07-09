from __future__ import annotations 

from sqlalchemy.orm import Session, joinedload

from .. import models, schemas

from datetime import datetime, timedelta, date




class DottoreService:

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_dottore(self, id_dottore: int) -> models.Dottore | None:
        return self.db.query(models.Dottore).options(joinedload(models.Dottore.specializzazione)).filter(models.Dottore.id == id_dottore).first()

    def lista_specializzazioni(self) -> list[models.Specializzazione]:
        return self.db.query(models.Specializzazione).order_by(models.Specializzazione.nome).all()
    
    def lista_dottori(self, specializzazione_id: int | None = None) -> list[models.Dottore]:
        lista = self.db.query(models.Dottore).options(joinedload(models.Dottore.specializzazione))
        if specializzazione_id is not None:
            lista = lista.filter(models.Dottore.id_specializzazione == specializzazione_id)
        return lista.all()
    
    def lista_disponibilita(self, id_dottore: int, data: date | None = None) -> list[models.Disponibilita]:

        data = data or date.today()
        lista = self.db.query(models.Disponibilita).filter(models.Disponibilita.id_dottore == id_dottore, models.Disponibilita.data >= data)
        lista = lista.filter(models.Disponibilita.prenotato == False)
        return lista.order_by(models.Disponibilita.data, models.Disponibilita.orario_inizio).all()



    def add_disponibilita(self, dottore: models.Dottore, data: schemas.CreaDisponibilita): # divide gli appuntamenti in posti di durate fisse

        salto = timedelta(minutes=data.durata)
        cursor = datetime.combine(data.data, data.orario_inizio)
        fine = datetime.combine(data.data, data.orario_fine)
        if  self.db.query(models.Disponibilita).filter(
            models.Disponibilita.id_dottore == dottore.id,
            models.Disponibilita.data == data.data,
            models.Disponibilita.orario_inizio >= data.orario_inizio,
            models.Disponibilita.orario_inizio < data.orario_fine
        ).first():
                raise ValueError("Hai già inserito queste disponibilità")
        

        posti = []

        while cursor + salto <= fine:
            posto = models.Disponibilita(
                id_dottore=dottore.id,
                data=data.data,
                orario_inizio=cursor.time(),
                orario_fine=(cursor + salto).time(),
                prenotato=False,
            ) 

            self.db.add(posto)
            posti.append(posto)
            cursor += salto

        if not posti:
            raise ValueError("L'intervallo specificato non contiene nemmeno un posto")
            
        self.db.commit()
        for posto in posti:
            self.db.refresh(posto)
        return posti