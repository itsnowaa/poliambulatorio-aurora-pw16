from __future__ import annotations

from datetime import  datetime, timedelta, timezone
from typing import Any, Optional

from jose import JWTError, jwt      
from passlib.context import CryptContext

SECRET_KEY = "abc123"   # scritto per trasparenza del progetto, andrebbe messa in una variabile d'ambiente
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE = 60 * 8    # 60 minuti * 8, quindi 8 ore 

pwd_context = CryptContext(schemes=["bcrypt"], deprecated ="auto") #bcrypt serve contro gli attacchi a forza bruta sulle pw salvate

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)




def create_access_token(data: dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:

    to_encode = data.copy()     # per non modificare il dizionario originale
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)   # UN solo algoritmo di firma

def decode_access_token(token: str) -> Optional[dict[str, Any]]:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])    # lista di algoritmi accettati per la decodifica
    except JWTError:
        return None