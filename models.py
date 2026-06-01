from sqlmodel import Field, SQLModel
from enum import Enum

class Status(Enum):
    PENDENTE ="pendente"
    COMPLETA = "completa"


class Tarefa(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    titulo: str
    descricao: str
    status : Status = Field(default= Status.PENDENTE)
    proprietario: str

