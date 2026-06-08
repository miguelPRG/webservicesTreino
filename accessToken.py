"""
(b) (50 valores) Autenticação e Autorização
Proteja os endpoints utilizando um sistema de autenticação baseado em JWT (JSON Web Tokens)
ou tokens estáticos. Devem existir dois níveis de permissão:
• User: Permissão para criar e listar tarefas.
• Admin: Permissão total para criar, listar e eliminar tarefas.

"""

from datetime import datetime, timedelta, timezone
from typing import Annotated
import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from jwt.exceptions import InvalidTokenError
from datetime import datetime, timedelta
from model import Role
from fastapi.responses import JSONResponse

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(email: str, role: Role = Role.USER, agora: datetime = datetime.now()):

    to_encode = {
        "email": email,
        "role": role,
        "iat": agora.timestamp(),
        "exp": (agora + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)).timestamp()
    }
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def validate_token(token: str):
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_406_NOT_ACCEPTABLE,
        detail="Token inválido",
    )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload

    except InvalidTokenError:
        raise credentials_exception

def create_token_response(email: str, token: str):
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