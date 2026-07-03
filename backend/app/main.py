from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routers import appuntamenti, auth, dottori, specializzazioni

#Se non ci sono tabelle, le crea
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Progetto_16 API", 
    description="Applicazione API REST per la gestione di prenotazione di visite specialistiche.",
    version="1.0.0",
    )

#abilitazione CORS

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],    # per semplicità del progetto mettiamo *, ma andrebbe ristretto al dominio reale del frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)    

app.include_router(auth.router)
app.include_router(appuntamenti.router)
app.include_router(dottori.router)
app.include_router(specializzazioni.router)

@app.get("/api/health", tags=["Sistema"])   # check rapido su uvicorn se sta rispondendo o no. 
def health_check() -> dict[str, str]:
    return {"status": "ok"}