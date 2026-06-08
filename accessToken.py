"""
(b) (50 valores) Autenticação e Autorização
Proteja os endpoints utilizando um sistema de autenticação baseado em JWT (JSON Web Tokens)
ou tokens estáticos. Devem existir dois níveis de permissão:
• User: Permissão para criar e listar tarefas.
• Admin: Permissão total para criar, listar e eliminar tarefas.
"""

import jwt
from jwt.exceptions import InvalidTokenError
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi import HTTPException, status
from datetime import datetime, timedelta
from models import Role
import logging

# to get a string like this run:
# openssl rand -hex 32
SECRET_KEY = "bf01f5f702b91cf485b5f5446559261afcdc98bbc85f139aea7dd6a80a82b815"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def create_access_token(email: str, role: Role):
    
    agora = datetime.now()

    to_encode = {
        "email": email,
        "role": role,
        "iat": agora.timestamp(),
        "exp": (agora + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)).timestamp()
    }
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_access_token(token: str):

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except (InvalidTokenError):
        logging.warning("Token não válido")
        raise credentials_exception
    

def create_token_response(token: str):
    """Cria uma resposta com o token JWT num cookie httponly"""
    response = JSONResponse(content={"message": "Login bem-sucedido"})
    response.set_cookie(
        key="jwt",
        value=token,
        httponly=True,
        secure=True,
        samesite="Lax",
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    return response