from __future__ import annotations

from sqlalchemy.orm import Session, joinedload

from .. import models, schemas


class AppuntamentoService:

    def __init__(self, db: Session) -> None:
        self.db = db

    def prenota(self, paziente: models.Paziente, data: schemas.CreaAppuntamento) -> models.Appuntamento:

        posto = self.db.get(models.Disponibilita, data.id_disponibilita)

        if posto is None:
            raise ValueError("Posto non trovato")
        if posto.prenotato:
            raise ValueError("Il posto selezionato non è piu' disponibile")
        
        appuntamento = models.Appuntamento(
            id_paziente = paziente.id,
            id_dottore = posto.id_dottore,
            id_disponibilita = posto.id,
            motivo = data.motivo,
            status = models.AppointmentStatus.ATTESA,
        )

        posto.prenotato = True

        self.db.add(appuntamento)
        self.db.commit()
        self.db.refresh(appuntamento)
        return appuntamento
    
    def get(self, appuntamento_id: int) -> models.Appuntamento | None:
        return (
            self.db.query(models.Appuntamento).options(
                joinedload(models.Appuntamento.paziente), 
                joinedload(models.Appuntamento.dottore), 
                joinedload(models.Appuntamento.disponibilita),
            )
            .filter(models.Appuntamento.id==appuntamento_id)
            .first()
        )

    def lista_per_pazienti(self, paziente_id: int)  -> list[models.Appuntamento]:
        return self.db.query(models.Appuntamento).filter(models.Appuntamento.id_paziente == paziente_id).order_by(models.Appuntamento.creazione.desc()).all()
    
    def lista_per_dottori(self, dottore_id: int) -> list[models.Appuntamento]:
        return self.db.query(models.Appuntamento).filter(models.Appuntamento.id_dottore == dottore_id).order_by(models.Appuntamento.creazione.desc()).all()
    



    def annulla(self, appuntamento: models.Appuntamento, utente: models.Utente) -> models.Appuntamento:

        if not utente.id in (appuntamento.id_paziente, appuntamento.id_dottore):
            raise PermissionError("Non puoi annullare un appuntamento non previsto per te")

        if appuntamento.status in (models.AppointmentStatus.ANNULLATO, models.AppointmentStatus.COMPLETATO):
            raise ValueError("L'appuntamento è gia' stato annullato o completato")
        
        appuntamento.annulla()

        self.db.commit()
        self.db.refresh(appuntamento)
        return appuntamento
    

    def update_status(self, appuntamento: models.Appuntamento, dottore: models.Dottore, new_status: models.AppointmentStatus) -> models.Appuntamento:

        if not (appuntamento.id_dottore == dottore.id):
            raise PermissionError("Questo appuntamento non appartiene a questo dottore")
        
        if new_status == models.AppointmentStatus.ANNULLATO:
            appuntamento.annulla()
        else:
            appuntamento.status = new_status
        
        self.db.commit()
        self.db.refresh(appuntamento)
        return appuntamento
        
