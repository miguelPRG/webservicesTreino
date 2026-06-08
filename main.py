from fastapi import FastAPI, Request, HTTPException, status, APIRouter, Query
from database import create_db_and_tables, SessionDep
from contextlib import asynccontextmanager
from accessToken import verify_access_token, create_access_token, create_token_response
from models import Tarefa, User
from typing import Annotated
from models import Role
import logging
from sqlmodel import select
from pwdlib import PasswordHash

"""
(d) (40 valores) Logging e Documentação
    • Logging: Implemente um sistema de registo de eventos (logging) nativo do Python. Deve
    registar com o nível INFO o sucesso na criação de tarefas, e com o nível WARNING todas as
    tentativas de acesso não autorizadas.
    • Documentação: A API deve ser auto-documentada e testável através da interface nativa do
    Swagger UI gerada pelo FastAPI.
"""

logger = logging.basicConfig(level="INFO")
password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummypassword")



@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)

router = APIRouter(prefix="/api/v1")

@app.middleware("http")
async def midleware(request: Request, call_next):

    if request.url.path in ["/docs", "/openapi.json", "/api/v1/login"]:
        return await call_next(request)

    token = request.cookies.get("jwt")

    if not token:
        logging.warning("Token não encontrado")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token não encontrado")
    
    request.state.jwt = verify_access_token(token)

    return await call_next(request)


"""
(c) (80 valores) Endpoints da API (RESTful & Versões)
Desenhe a API aplicando regras de versionamento no URL (ex: /api/v1/...) para as seguintes
operações:
• Criação de uma nova tarefa (User e Admin).
• Listagem de tarefas (User e Admin).
• Remoção de uma tarefa por ID (Apenas Admin).
"""

@router.post("/tarefa", summary="Criar tarefas", tags=["Tarefa"], responses={
    200: {"description": "Tarefa Criada com sucesso"},
    400: {"description": "Erro ao criar tarefa"}
})
async def create_tarefa(tarefa: Tarefa, session: SessionDep):
    """
        Esta função cria uma tarefa
        **Permissões:** User e Admin
    """
    session.add(tarefa)
    session.commit()
    session.refresh(tarefa)
    logging.info("Tarefa criada com sucesso")
    return tarefa

@router.get("/tarefas", summary="Listar tarefas", tags=["Tarefa"], responses={
    200: {"description": "Lista de tarefas criadas com sucesso"},
    400: {"description": "Erro ao retornar lista de tarefas"}
})
async def list_tarefas(
    session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
) -> list[Tarefa]:
    """
        Esta função lista todas as tarefas
        **Permissões:** User e Admin
    """
    heroes = session.exec(select(Tarefa).offset(offset).limit(limit)).all()
    return heroes

@router.delete("/tarefa/{tarefa_id}", summary="Apagar uma tarefa específica", tags=["Tarefa"], responses={
    200: {"description": "Tarefa apagada com sucesso"},
    400: {"description": "Erro ao apagar Tarefa"}
})
async def delete_tarefa(tarefa_id: str, session: SessionDep, request: Request):
    """
        Esta função permite apagar tarefas
        **Permissões:** Admin
    """
    tarefa = session.get(Tarefa, tarefa_id)
    if not tarefa:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tarefa não encontrada")
    
    jwt = request.state.jwt

    if jwt and jwt.get("role") == Role.ADMIN.value:
        session.delete(tarefa)
        session.commit()
        return {"ok": True}

    else:
        logging.warning("Não tem autorização para apagar tarefas")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Não tem autorização para apagar tarefas")
    

@router.post("/login", summary="Função de login", tags=["Autenticação"], responses={
    200: {"description": "User logado com sucesso"},
    400: {"description": "Erro ao efetuar login"}
})
async def login(email: str, password: str, session: SessionDep):

    """
        Função de login. Fodas-ssssse
    """

    user_found = select(User).where(User.email == email)

    if not user_found or not password_hash.verify(password, user_found.password):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Utilizador não encontrado ou passowrd incorreta")
    
    token = create_access_token(email, user_found.role.value)
    logging.info(f"Login bem-sucedido: {email}")
    
    return create_token_response(token)


app.include_router(router=router)