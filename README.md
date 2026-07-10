# Poliambulatorio Aurora

## Descrizione del progetto 

Il progetto "Poliambulatorio Aurora" è un'applicazione web full-stack sviluppata per la gestione di un poliambulatorio, realizzata secondo 
un'architettura basata su API REST. L'obiettivo è quello di semplificare e modernizzare il servizio di prenotazione, permettendo
a pazienti e dottori di interagire in modo semplice e sicuro attraverso un'interfaccia web.
L'applicazione utilizza un sistema di autenticazione basato su JSON Web Token (JWT) e implementa una gestione dei ruoli che distingue
pazienti e dottori, garantendo a ciascuno l'accesso alle sole funzionalità autorizzate.


## Tecnologie utilizzate

- **Linguaggi:** Python, JavaScript, HTML5, CSS3
- **Backend:** FastAPI, SQLAlchemy, Pydantic, Passlib, python-jose (JWT)
- **Frontend:** HTML 5, CSS3, JavaScript, Bootstrap 5.3.3
- **Database:** SQLite

## Funzionalità

- Registrazione e autenticazione di pazienti e dottori
- Autenticazione tramite JSON Web Token (JWT)
- Gestione delle specializzazioni mediche
- Inserimento e gestione delle disponibilità dei dottori
- Prenotazione, visualizzazione e annullamento degli appuntamenti
- Gestione dello stato degli appuntamenti
- API REST documentate automaticamente con Swagger UI

## Requisiti

- Python 3.11 o superiore
- pip
- Git (opzionale, per clonare il repository)


## Avvio del progetto

### 1 (Opzionale) Clonazione del repository

```bash
    git clone https://github.com/itsnowaa/poliambulatorio-aurora-pw16.git
    cd poliambulatorio-aurora-pw16
```

### 2. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python seed.py
uvicorn app.main:app --reload
```
> **Nota (Windows):** Se il comando `venv\Scripts\activate` restituisce un errore di autorizzazione, eseguire prima il seguente comando in PowerShell:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
Il comando `seed.py` inizializza il database con i dati necessari per il primo avvio.
Il server API sarà disponibile su `http://127.0.0.1:8000`.  
La documentazione API:
- Swagger UI: `http://127.0.0.1:8000/docs`.
- ReDoc: `http://127.0.0.1:8000/redoc`.

### 3. Frontend

```bash
cd frontend
python -m http.server 5500
```

Aprire il browser su `http://127.0.0.1:5500/index.html`.

## Credenziali demo (seed)

> Le credenziali riportate sono generate automaticamente tramite lo script `seed.py`.

| Ruolo    | Email                        | Password  |
|----------|------------------------------|-----------|
| Paziente | laurabianchi@email.finta     | ciao1234  |
| Dottore  | alessandroriva@email.finta   | ciao1234  |
| Dottore  | chiaramoretti@email.finta    | ciao1234  |
| Dottore  | elenarostagno@email.finta    | ciao1234  |
| Dottore  | fabiomarini@email.finta      | ciao1234  |
| Dottore  | laura.verdi@email.finta      | ciao1234  |
| Dottore  | giuliacasetta@email.finta    | ciao1234  |
| Dottore  | robertogatti@email.finta     | ciao1234  |




## Struttura del progetto

```
Poliambulatorio-Aurora/
├── backend/
│   ├── app/
│   │   ├── routers/        # Endpoint API
│   │   ├── services/       # Logica di business
│   │   ├── database.py     # Engine e sessione SQLAlchemy
│   │   ├── dependencies.py # Guard JWT per ruolo corrente
│   │   ├── main.py         # Entry point FastAPI
│   │   ├── models.py       # Modelli database
│   │   ├── schemas.py      # Schemi Pydantic
│   │   └── security.py     # JWT e hashing password
│   ├── seed.py             # Popolamento database demo
│   └── requirements.txt
└── frontend/
    ├── index.html          # Login e registrazione
    ├── paziente.html       # Dashboard paziente
    ├── dottore.html        # Dashboard dottore
    ├── js/
    │   ├── api.js          # Client HTTP e gestione sessione
    │   ├── auth.js         # Login, registrazione, guard ruolo
    │   ├── paziente.js     # Logica dashboard paziente
    │   └── dottore.js      # Logica dashboard dottore
    └── css/
        └── style.css
```

## Limitazioni note e possibili miglioramenti

- I dottori non possono eliminare le disponibilità già pubblicate.
- Il frontend non è compatibile con VS Code Live Server (interferenza dello script di live reload con le richieste asincrone); usare `python -m http.server` per il testing.
- Non è implementato un sistema di notifiche (email o push) per conferme/annullamenti appuntamento.
- La ricerca dei dottori è limitata alla specializzazione; non è possibile filtrare per nome o disponibilità.
- Le disponibilità vengono mostrate solo per date future; non è presente uno storico delle disponibilità per il dottore.


