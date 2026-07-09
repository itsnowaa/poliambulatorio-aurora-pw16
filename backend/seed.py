from app.database import Base, Sessionlocal, engine
from app import models
from app import security
from app.services.dottore_service import DottoreService
from app import schemas
from datetime import date, time, timedelta

PASSWORD_DEMO = "ciao1234"

def seed():

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = Sessionlocal()

    

    Cardiologia = models.Specializzazione(nome="Cardiologia", descrizione="Diagnosi e cura delle malattie del cuore")
    Dermatologia = models.Specializzazione(nome="Dermatologia", descrizione="Diagnosi e cura delle malattie della pelle")
    Pediatria = models.Specializzazione(nome="Pediatria", descrizione="Diagnosi e cura delle malattie dell'apparato muscolo-scheletrico")
    Neurologia =models.Specializzazione(nome="Neurologia", descrizione="Diagnosi e cura delle malattie neurologiche")
    Oftalmologia = models.Specializzazione(nome="Oftalmologia", descrizione="Diagnosi e cura delle malattie degli occhi")
    Ematologia = models.Specializzazione(nome="Ematologia", descrizione="Diagnosi e cura delle malattie del sangue")

    db.add_all([Cardiologia, Dermatologia,  Pediatria, Neurologia, Oftalmologia, Ematologia])
    db.commit()

   

    dottore_cardiologo = models.Dottore(
        email = "alessandroriva@email.finta",
        hashed_password = security.hash_password(PASSWORD_DEMO),
        full_name = "Alessandro Riva",
        id_specializzazione = Cardiologia.id,
        licenza = "BO123456",
        biografia = "Specialista in cardiologia clinica e diagnostica strumentale. Si occupa di ipertensione e prevenzione del rischio cardiovascolare.",
    )

    dottore_dermatologo = models.Dottore(
        email = "chiaramoretti@email.finta",
        hashed_password = security.hash_password(PASSWORD_DEMO),
        full_name = "Chiara Moretti",
        id_specializzazione = Dermatologia.id,
        licenza = "FI123456",
        biografia = "Esperta nella diagnosi dei tumori cutanei e nella cura dell'acne giovanile. Esegue mappatura dei nei in sede.",
    )

    dottore_pediatrico = models.Dottore(
        email = "elenarostagno@email.finta",
        hashed_password = security.hash_password(PASSWORD_DEMO),
        full_name = "Elena Rostagno",
        id_specializzazione = Pediatria.id,
        licenza = "TO123456",
        biografia = "Dedicata alla salute dei bambini dalla nascita all'adolescenza. Esperta in supporto all'allattamento e svezzamento.",
    )

    dottore_neurologo = models.Dottore(
        email = "fabiomarini@email.finta",
        hashed_password = security.hash_password(PASSWORD_DEMO),
        full_name = "Fabio Marini",
        id_specializzazione = Neurologia.id,
        licenza = "MI123456",
        biografia = "Specializzato nella diagnosi e nel trattamento dei disturbi del sonno, delle cefalee croniche e delle malattie neurodegenerative.",
    )
    dottore_neurologo2 = models.Dottore(
    email = "laura.verdi@email.finta",
    hashed_password = security.hash_password(PASSWORD_DEMO),
    full_name = "Laura Verdi",
    id_specializzazione = Neurologia.id,
    licenza = "RM987654",
    biografia = (
        "Esperta nella gestione dell'epilessia, dei disturbi del movimento e "
        "delle neuropatie periferiche. Approccio clinico basato su diagnosi "
        "precise e percorsi terapeutici personalizzati."
    ),
)

    dottore_oftalmologo = models.Dottore(
        email = "giuliacasetta@email.finta",
        hashed_password = security.hash_password(PASSWORD_DEMO),
        full_name = "Giulia Casetta",
        id_specializzazione = Oftalmologia.id,
        licenza = "RO123456",
        biografia = "Esperta nella chirurgia refrattiva per la correzione di miopia e astigmatismo. Si occupa di prevenzione del glaucoma e screening pediatrico.",
    )

    dottore_ematologo = models.Dottore(
        email = "robertogatti@email.finta",
        hashed_password = security.hash_password(PASSWORD_DEMO),
        full_name = "Roberto Gatti",
        id_specializzazione = Ematologia.id,
        licenza = "NA123456",
        biografia = "Specialista nello studio e nella cura delle malattie del sangue, tra cui anemie, disturbi della coagulazione e patologie immuno-ematologiche.",
    )

    db.add_all([dottore_cardiologo, dottore_dermatologo, dottore_pediatrico, dottore_neurologo, dottore_neurologo2, dottore_oftalmologo, dottore_ematologo])
    db.commit()



    disponibilita_cardiologo = DottoreService(db).add_disponibilita(
        dottore_cardiologo, schemas.CreaDisponibilita(data = date(2026, 7, 2), orario_inizio= time(9,0), orario_fine= time(13,0), durata=30))
    
    disponibilita_dermatologo = DottoreService(db).add_disponibilita(
        dottore_dermatologo, schemas.CreaDisponibilita(data =  date(2026, 7, 3), orario_inizio= time(9,0), orario_fine= time(13,0), durata=30))
    
    disponibilita_pediatrico_mattina = DottoreService(db).add_disponibilita(
        dottore_pediatrico, schemas.CreaDisponibilita(data =  date(2026, 7, 3), orario_inizio= time(9,0), orario_fine= time(13,0), durata=30))
    disponibilita_pediatrico_pomeriggio = DottoreService(db).add_disponibilita(
        dottore_pediatrico, schemas.CreaDisponibilita(data =  date(2026, 7, 3), orario_inizio= time(15,0), orario_fine= time(18,0), durata=30))
    
    disponibilita_neurologo = DottoreService(db).add_disponibilita(
        dottore_neurologo, schemas.CreaDisponibilita(data =  date(2026, 7, 4), orario_inizio= time(9,0), orario_fine= time(13,0), durata=30))
    disponibilita_neurologo2 = DottoreService(db).add_disponibilita(
        dottore_neurologo2, schemas.CreaDisponibilita(data =  date(2026, 7, 4), orario_inizio= time(9,0), orario_fine= time(13,0), durata=30))
    
    disponibilita_oftalmologo_mattina = DottoreService(db).add_disponibilita(
        dottore_oftalmologo, schemas.CreaDisponibilita(data =  date(2026, 7, 1), orario_inizio= time(9,0), orario_fine= time(13,0), durata=30))
    disponibilita_oftalmologo_pomeriggio = DottoreService(db).add_disponibilita(
        dottore_oftalmologo, schemas.CreaDisponibilita(data =  date(2026, 7, 1), orario_inizio= time(15,0), orario_fine= time(18,0), durata=30))

    disponibilita_ematologo = DottoreService(db).add_disponibilita(
        dottore_ematologo, schemas.CreaDisponibilita(data =  date(2026, 7, 1), orario_inizio= time(9,0), orario_fine= time(13,0), durata=30))
    
    #commit non serve, avviene già in add_disponibilita


    paziente_demo = models.Paziente(
        email = "laurabianchi@email.finta",
        hashed_password = security.hash_password(PASSWORD_DEMO),
        full_name = "Laura Bianchi",
        data_di_nascita = date(1998, 5, 14),
        telefono = "3331234567",
        codice_fiscale = "BNCRA88E54H501ZA",
    )

    db.add(paziente_demo)
    db.commit()

    db.close()
    print("Database PROVA completato. Pw comune:", PASSWORD_DEMO)




if __name__ == "__main__":
    seed()