from pwdlib import PasswordHash
import logging


password_hash = PasswordHash.recommended()



def hash_password(password: str) -> str:
    return password_hash.hash(password)





#VERIFICAR SENHA COM a senha hasheada
def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    return password_hash.verify(
        plain_password,
        hashed_password
    )





# JWT ACCESS TOKEN

from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from app.core.config import settings

logger = logging.getLogger(__name__)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


#gerar token de acesso
def generate_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)



def generate_refresh_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)



# para obter o usuário atual a partir do token de acesso
def get_current_user(token: str | None = Depends(oauth2_scheme)):
    if not token:
        logger.warning("Authentication rejected: missing Bearer token.")
        raise HTTPException(status_code=401, detail="Credenciais de autenticação ausentes.", headers={"WWW-Authenticate": "Bearer"})

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )

        #user = payload.get("user")
        if payload.get("type") != "access":
            logger.warning("Authentication rejected: JWT is not an access token.")
            raise HTTPException(status_code=401, detail="Token inválido")
        return payload



        
    except JWTError:
        logger.exception("Authentication rejected: JWT decoding failed.")
        raise HTTPException(status_code=401, detail="Token inválido ou expirado"
        )

    
#para decodificar token
def decode_refresh_token(token: str):
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )

        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Token inválido")
        return payload
    except JWTError:
        logger.exception("Authentication rejected: JWT decoding failed.")
        raise HTTPException(status_code=401, detail="Token inválido ou expirado"
        )



    







# pare geração de hash e confirmação do email
    
import secrets



#gera um token aleatorio adequado para url
def generate_secure_token() -> str:
    return secrets.token_urlsafe(32)



import hashlib


#codifica o token para hash
def hash_token(token: str) -> str:
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()
