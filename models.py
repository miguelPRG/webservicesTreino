"""
    (a) (30 valores) Modelo de Dados (Entidade Tarefa)
Cada tarefa deve ser armazenada numa base de dados relacional (SQLite ou em memória) e possuir
a seguinte estrutura:
• id: Inteiro (int) ou Identificador Único (UUID).
• título: Texto (string).
• descrição: Texto (string).
• status: Estado da tarefa (pendente ou completa).
• proprietário: Identificador do utilizador dono da tarefa (string).
"""

from sqlmodel import SQLModel, Field
from enum import Enum

class Status(Enum):
    PENDENTE = "pendente"
    COMPLETA = "completa"

class Tarefa(SQLModel, table=True):
    id: int = Field(primary_key=True, default=None)
    titulo: str 
    descricao: str
    status : Status = Field(default= Status.PENDENTE.value)
    proprietario: str

class Role(Enum):
    USER = "user"
    ADMIN = "admin"

class User(SQLModel, table=True):
    id: str = Field(default=None, primary_key=True)
    email: str = Field(index=True)
    password: str
    role: Role = Field(default=Role.USER.value)