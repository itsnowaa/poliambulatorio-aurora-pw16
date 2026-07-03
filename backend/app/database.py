from pathlib import Path
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker, Session

class Base(DeclarativeBase):            #classe dove erediteranno tutti i modelliORM del database
    pass

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_URL = f"sqlite:///{BASE_DIR / 'pw_16.db'}"

engine = create_engine(DATABASE_URL, connect_args = {"check_same_thread": False})

Sessionlocal = sessionmaker( bind = engine, autocommit = False, autoflush = False )



def get_db() -> Generator[Session, None, None]:     #fastAPI passerà questa funzione come dependency, e ogni volta che sarà chiamata,
                                                    # creerà una nuova sessione al database, la passerà alla funzione che ne ha bisogno                                               #  e poi chiuderà la sessione dopo l'uso.
    db = Sessionlocal()                             #  e poi chiuderà la sessione dopo l'uso ANCHE in caso di errore

    try: 
        yield db

    finally:
        db.close()

