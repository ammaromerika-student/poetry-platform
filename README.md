# Poetry Platform

A place to publish, discover and collect poems.

- **Backend:** Python, FastAPI, SQLAlchemy
- **Frontend:** React, Vite, Zustand
- **Database:** PostgreSQL, in Docker
- **Automation:** n8n, in Docker
- **AI assistants:** an MCP server
- **Asking about poems:** local models in Ollama, with a pgvector index

The project is built in phases. See [the roadmap](specs/roadmap.md) for progress,
and [the mission](specs/mission.md) and [tech stack](specs/tech-stack.md) for the
design.

## Prerequisites

- [Git](https://git-scm.com/)
- [Python](https://www.python.org/) 3.11 or newer (developed on 3.14)
- [Node.js](https://nodejs.org/) 22.12 or newer (developed on 24)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/), running

## First-time setup

Get the code:

```
git clone https://github.com/ammaromerika-student/poetry-platform.git
cd poetry-platform
```

Then run the commands for your system from the project folder.

**Windows (PowerShell)**

```powershell
Copy-Item backend/.env.example backend/.env
Copy-Item frontend/.env.example frontend/.env

python -m venv backend/.venv
backend\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt

npm install --prefix frontend
```

**macOS and Linux**

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt

npm install --prefix frontend
```

The example settings work as they are for local development.

## Run the app

**1. Database, Ollama and n8n**, from the project folder:

```
docker compose up -d --wait
```

The first time, also download the two models that asking about poems uses,
about 2.3 GB:

```
docker compose exec ollama ollama pull nomic-embed-text
docker compose exec ollama ollama pull llama3.2:3b
```

**2. Backend**, in a second terminal. It creates or updates the tables, adds
sample data, then starts the API:

```powershell
# Windows
cd backend
.venv\Scripts\python.exe -m alembic upgrade head
.venv\Scripts\python.exe -m app.seed
.venv\Scripts\python.exe -m app.indexing
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

```bash
# macOS and Linux
cd backend
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m app.seed
.venv/bin/python -m app.indexing
.venv/bin/python -m uvicorn app.main:app --reload
```

The sample users are `amal`, `badr` and `celine` (`amal@example.com` and so on).
They all use the password `poetry-sample-1`. Log in with one in the app, or
register your own account there. Your account page is at `/account`.
The seed script does nothing if the database already has users. The password is
public, so never load this data into a live app.

**3. Frontend**, in a third terminal:

```
cd frontend
npm run dev
```

| What | Address |
| --- | --- |
| App | http://localhost:5173 |
| API documentation | http://127.0.0.1:8000/docs |
| Health check | http://127.0.0.1:8000/api/health |
| n8n (automation) | http://localhost:5678 |

`app.indexing` adds poems that are missing from the search index, such as the
sample data or poems saved while Ollama was stopped.

The health check should answer `{"status":"ok","database":"ok"}`.

**To stop:** press Ctrl+C in the backend and frontend terminals, then run
`docker compose stop`. Your data is kept. `docker compose down -v` deletes it.

After pulling new changes, install the backend requirements and frontend
packages again (see first-time setup)
and run `alembic upgrade head` as above. Also copy any new settings from
`backend/.env.example` into your `backend/.env`.

## Asking about poems

The **Ask** page, at http://localhost:5173/ask, answers questions about the poems
and links to the ones it used. Anyone can ask, in English. Two models run in
Ollama on your computer, so there is no API key and nothing to pay.

It needs the database, Ollama, the two models and the search index, all set up
under [Run the app](#run-the-app).

- A poem is indexed when it is saved. If Ollama was stopped then, run
  `python -m app.indexing` from `backend/` with the virtual environment's Python.
- Without a graphics card an answer can take a minute or more, and only one is
  written at a time.
- A question that no poem matches closely gets "No poem here seems to be about
  that". Try naming the subject more exactly.
- The answering model is small and can get details wrong. Check the linked poems.

## Daily poem digest

An n8n workflow writes the poems of the last 24 hours to
`automation/output/digest-YYYY-MM-DD.md`, every day at 08:00 Sarajevo time.
It reads them from the public API and needs no passwords or tokens.

**Import it**, once, from the project folder, after `docker compose up -d --wait`:

```
docker compose cp automation/daily-digest.json n8n:/tmp/daily-digest.json
docker compose exec n8n n8n import:workflow --input=/tmp/daily-digest.json
docker compose exec n8n n8n publish:workflow --id=dailyPoemDigest1
docker compose restart n8n
```

Publishing turns the daily schedule on. Importing again replaces the workflow,
including any changes made to it in n8n, and needs publishing again.

**Run it now:** start the backend, open http://localhost:5678 (the first visit
asks you to create a local account), open **Daily poem digest** and execute it
with the **Run by hand** trigger. Then open the file in `automation/output/`.

The scheduled run needs this computer, Docker and the backend to be running at
08:00. A missed day is not made up later. To change the time zone, edit
`GENERIC_TIMEZONE` and `TZ` in `docker-compose.yml`.

On Linux, create `automation/output` yourself before starting n8n and make sure
user 1000 can write to it. n8n also cannot reach a backend that listens only on
`127.0.0.1`, so start it with `--host 0.0.0.0`, which makes it reachable from
your network too.

## MCP server

`backend/mcp_server.py` lets an AI assistant search, read, ask about and publish poems. It
uses the app's API, so the backend must be running.

| Tool | What it does |
| --- | --- |
| `search_poems` | Finds poems by text or author, newest first |
| `read_poem` | Reads one whole poem |
| `ask_poems` | Answers a question from the poems, with sources |
| `create_poem` | Publishes a poem as your account |

**1.** To allow publishing, put the account's email and password in
`backend/.env`. Searching and reading work without them.

```
POETRY_EMAIL=you@example.com
POETRY_PASSWORD=your-password
```

**2.** Connect it to Claude Code, once, from the project folder:

```powershell
# Windows
claude mcp add poetry -- "$PWD\backend\.venv\Scripts\python.exe" "$PWD\backend\mcp_server.py"
```

```bash
# macOS and Linux
claude mcp add poetry -- "$PWD/backend/.venv/bin/python" "$PWD/backend/mcp_server.py"
```

**3.** Start a new Claude Code session in the project folder. `/mcp` should show
`poetry` as connected. Then ask, for example, "Search the poetry platform for
poems by amal" or "Publish a short poem about the sea".

Published poems are public at once, so read what the assistant is about to
publish before you allow it. Other assistants can run the same command over
stdio.

## Tests and checks

Backend tests, from `backend/`. Start the database first: the tests use a
separate `poetry_test` database, which they create if it is missing.

```powershell
# Windows
.venv\Scripts\python.exe -m pytest
```

```bash
# macOS and Linux
.venv/bin/python -m pytest
```

Frontend checks, from `frontend/`:

```
npm run lint
npm run build
```

## Settings

| File | Setting | Purpose |
| --- | --- | --- |
| `backend/.env` | `DATABASE_URL` | PostgreSQL connection |
| `backend/.env` | `TEST_DATABASE_URL` | Database for the tests; its name must end in `_test` |
| `backend/.env` | `JWT_SECRET` | Required. Signs log in tokens; at least 32 characters |
| `backend/.env` | `JWT_EXPIRE_MINUTES` | How long a log in lasts; 60 if not set |
| `backend/.env` | `OLLAMA_URL` | Address of Ollama; the default suits Docker Compose |
| `backend/.env` | `CORS_ORIGINS` | Frontend addresses allowed to call the API, separated by commas |
| `frontend/.env` | `VITE_API_URL` | Address of the backend |

`.env` files are never committed. Restart the backend or frontend after changing
one.

## Common problems

- **"failed to connect to the docker API":** Docker Desktop is not running. Start
  it and wait until the engine is ready.
- **The app says "Something went wrong" or the health check reports the database
  as unavailable:** run `docker compose up -d --wait`, then reload.
- **"Could not reach the server":** the backend is not running, or
  `VITE_API_URL` is wrong. Open the app at `localhost:5173`, not
  `127.0.0.1:5173`, because the API only accepts the address in `CORS_ORIGINS`.
- **`database_url` "Field required":** `backend/.env` is missing. Copy it from
  `backend/.env.example`.
- **`jwt_secret` "Field required":** add `JWT_SECRET` from
  `backend/.env.example` to your `backend/.env`.
- **A port is already in use:** the app needs 5173, 8000, 5433, 5678 and 11434. Stop whatever
  is using the port. The database uses 5433 so that it does not clash with a
  PostgreSQL already installed on 5432.
