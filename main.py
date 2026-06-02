from fastapi import FastAPI, Request, APIRouter, Query, HTTPException
from contextlib import asynccontextmanager
from accessToken import verify_access_token
from database import create_db_and_tables, SessionDep
from models import Tarefa
from sqlmodel import select
from typing import Annotated
import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
)
logger = logging.getLogger("webservicesTreino")

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()

app = FastAPI(
    title= "Serviço de Gestão de Tarefas"
)
router = APIRouter(prefix= "/api/v1")

@app.middleware("http")
async def handle_middleware(request: Request, call_next):
    
    # Isto assumindo que o jwt é enviado por cookies
    jwt_token = request.cookies.get("jwt")
    request.jwt = verify_access_token(jwt_token)
    return await call_next(request)
    

@app.get("/")
def read_root():
    logger.info("Teste de conexão bem sucedido")
    return {"Hello": "World"}

@router.post("/tarefas", tags=["Tarefas"])
async def create_tarefa(tarefa: Tarefa , session: SessionDep):
    session.add(tarefa)
    session.commit()
    session.refresh(tarefa)
    logger.info("tarefa criado com sucesso")
    return tarefa

@router.get("/tarefas", tags=["Tarefas"])
def read_tarefas(
    session: SessionDep, offset: int = 0, limit: Annotated[int, Query(le=100)] = 100 ) -> list[Tarefa]:
    tarefas = session.exec(select(Tarefa).offset(offset).limit(limit)).all()
    logger.info("Tarefas retornadas com sucesso")
    return tarefas

@router.delete("/tarefas/{tarefa_id}", tags=["Tarefas"],
    responses={
        403: {"description": "Não tem permissão para apagar tarefas"}
    })
async def delete_tarefas(tarefa_id: int, session: SessionDep, request: Request):

    jwt = getattr(request, "jwt")

    if not jwt or jwt.get("role") != "Admin":
        logger.warning("Não tem autorização")
        raise HTTPException(status_code=403, detail="Não tem permissão para apagar tarefas")

    tarefa = session.get(Tarefa, tarefa_id)
    if not tarefa:
        logger.warning("Tarefa não encontrada")
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    session.delete(tarefa)
    session.commit()
    return {"ok": True}

app.include_router(router)
