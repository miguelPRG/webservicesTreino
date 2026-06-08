# API de Tarefas

API simples em FastAPI para gerir tarefas com autenticação por JWT e permissões `user`/`admin`.

## Instalação rápida

Criar ambiente virtual no Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

No Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instalar dependências essenciais:

```bash
pip install "fastapi[standard]" pyjwt "passlib[argon2]" sqlmodel
```

Ou, se quiseres usar o ficheiro do projeto:

```bash
pip install -r requirements.txt
```

## Como correr

```bash
fastapi dev
```

Depois abrir:

```text
http://127.0.0.1:8000/docs
```

O Swagger permite testar a API no browser.

## Estrutura do código

- `main.py`: cria a app FastAPI, define o middleware de autenticação e os endpoints `/api/v1/...`.
- `models.py`: define os modelos da base de dados: `Tarefa`, `User`, `Status` e `Role`.
- `database.py`: configura a ligação SQLite e cria as sessões da base de dados.
- `accessToken.py`: cria e valida tokens JWT e guarda o token num cookie `jwt`.

## Endpoints principais

- `POST /api/v1/login`: faz login e grava o JWT num cookie.
- `POST /api/v1/tarefa`: cria uma tarefa. Permissões: `user` e `admin`.
- `GET /api/v1/tarefas`: lista tarefas. Permissões: `user` e `admin`.
- `DELETE /api/v1/tarefa/{tarefa_id}`: apaga uma tarefa. Permissão: apenas `admin`.

## Notas rápidas

- A base de dados usada é SQLite: `database.db`.
- Os endpoints estão versionados com `/api/v1`.
- O logging usa o módulo nativo `logging` do Python.
- A documentação automática é gerada pelo FastAPI em `/docs`.
