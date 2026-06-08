from fastapi import FastAPI, Request, HTTPException, status, APIRouter, Query
from fastapi.responses import JSONResponse
from database import create_db_and_tables, SessionDep
from contextlib import asynccontextmanager
from accessToken import validate_token, Role, create_access_token, create_token_response
from model import Tarefa, User
from typing import Annotated
from sqlmodel import select
import logging
from pwdlib import PasswordHash

"""
    (d) (40 valores) Logging e Documentação
    • Logging: Implemente um sistema de registo de eventos (logging) nativo do Python. Deve
    registar com o nível INFO o sucesso na criação de tarefas, e com o nível WARNING todas as
    tentativas de acesso não autorizadas.
    • Documentação: A API deve ser auto-documentada e testável através da interface nativa do
    Swagger UI gerada pelo FastAPI.
"""

logger = logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Sistema de Criação e Registo de Tarefas")
router = APIRouter(prefix="/api/v1")

password_hash = PasswordHash.recommended()

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


@app.middleware("http")
async def middle(request: Request,call_next):

    # Rotas que não precisam de autenticação
    excluded_paths = ["/docs", "/openapi.json"]
    
    if request.url.path in excluded_paths:
        return await call_next(request)

    token = request.cookies.get("jwt")

    if not token:
        logging.warning("User não autenticado")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User não autenticado")

    request.jwt = validate_token(token)

    return await call_next(request)


"""
(c) (80 valores) Endpoints da API (RESTful & Versões)
Desenhe a API aplicando regras de versionamento no URL (ex: /api/v1/...) para as seguintes
operações:
• Criação de uma nova tarefa (User e Admin).
• Listagem de tarefas (User e Admin).
• Remoção de uma tarefa por ID (Apenas Admin).
"""

@router.post("/tarefa", 
    summary="Criar nova tarefa", 
    tags=["Tarefas"],
    responses={
        200: {"description": "Tarefa criada com sucesso"},
        400: {"description": "Dados de tarefa inválidos"},
        401: {"description": "User não autenticado"}
    }
)
async def create_tarefa(tarefa: Tarefa, session: SessionDep):
    """
    Cria uma nova tarefa na base de dados.
    
    **Permissões**: User e Admin
    """
    session.add(tarefa)
    session.commit()
    session.refresh(tarefa)
    logging.info("Tarefa criada com sucesso")
    return tarefa


@router.get("/tarefa", 
    summary="Listar tarefas", 
    tags=["Tarefas"],
    responses={
        200: {"description": "Lista de tarefas retornada com sucesso"},
        401: {"description": "User não autenticado"}
    }
)
async def list_tarefas(
    session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
):
    """
    Lista todas as tarefas com paginação.
    
    **Permissões**: User e Admin
    """
    tarefas = session.select(Tarefa).offset(offset).limit(limit).all()
    logging.info("Tarefas retornadas com sucesso")
    return tarefas


@router.delete("/tarefa/{tarefa_id}", 
    summary="Eliminar tarefa", 
    tags=["Tarefas"],
    responses={
        200: {"description": "Tarefa eliminada com sucesso"},
        404: {"description": "Tarefa não encontrada"},
        401: {"description": "Acesso negado (não é Admin)"}
    }
)
async def delete_tarefa(tarefa_id: int, session: SessionDep, request: Request):
    """
    Elimina uma tarefa pelo ID.
    
    **Permissões**: Apenas Admin
    """
    tarefa = session.get(Tarefa, tarefa_id)
    jwt = getattr(request, "jwt")

    if jwt and jwt.get("role") == Role.ADMIN.value:
        if not tarefa:
            logging.warning("Tarefa não encontrada")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tarefa não encontrada")
        session.delete(tarefa)
        session.commit()
        logging.info("Tarefa eliminada com sucesso")
        return {"ok": True}
    else:
        logging.warning("Acesso Negado.")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Acesso Negado.")
    

@router.post("/login", 
    summary="Login de utilizador", 
    tags=["Autenticação"],
    responses={
        200: {"description": "Login bem-sucedido"},
        401: {"description": "Email ou password inválidos"}
    }
)
async def login(email: str, password: str, session: SessionDep):
    """
    Autentica o utilizador e retorna um token JWT.
    
    **Parâmetros**:
    - email: Email do utilizador
    - password: Password do utilizador
    """
    user = session.select(User).where(User.email == email).first()
    
    if not user:
        logging.warning(f"Tentativa de login com email inexistente: {email}")
        raise HTTPException(status_code=401, detail="Email ou password inválidos")
    
    if not password_hash.verify(password, user.password):
        logging.warning(f"Tentativa de login com password incorreta: {email}")
        raise HTTPException(status_code=401, detail="Email ou password inválidos")
    
    token = create_access_token(email, Role[user.role])
    logging.info(f"Login bem-sucedido: {email}")
    
    return create_token_response(email, token)

app.include_router(router= router)