# Tech Stack

Items marked **(required)** are non-negotiable. The rest are supporting choices,
kept to the minimum needed.

## Backend

- **Python with FastAPI (required)**
- **SQLAlchemy (required)**: 2.x style, synchronous sessions
- **Pydantic (required)**: request and response schemas, plus settings from `.env`
- **Alembic**: database migrations
- **psycopg 3**: PostgreSQL driver
- **PyJWT** and **pwdlib (Argon2)**: tokens and password hashing
- **pytest**: unit and API tests

### API conventions

- All responses are JSON, except `204`, which has no body.
- Routes live under `/api`. List endpoints accept `limit` and `offset`.
- Errors use FastAPI's `{"detail": ...}` shape.
- CORS allows only the frontend origins listed in `.env`.

| Status | Used for |
| --- | --- |
| `200` | Successful read or update |
| `201` | Resource created |
| `204` | Successful delete |
| `401` | Missing, invalid or expired token |
| `403` | Signed in, but not the owner |
| `404` | Resource does not exist |
| `409` | Conflict, such as an email already registered |
| `422` | Request validation failed |
| `503` | A needed service is busy or unreachable, such as the model for asking |

### Authentication

- Email and password sign-up, with a unique username shown publicly.
- Login returns a short-lived JWT, sent as `Authorization: Bearer <token>`.
- Read endpoints are public. Write endpoints require a token.
  `POST /api/ask` changes nothing, so it is public too.
- Passwords are stored only as hashes. Emails never appear in public responses.
- No refresh tokens, email verification or password reset for now.

## Frontend

- **React with Vite (required)**: JavaScript
- **Zustand (required)**: shared state, including the signed-in user
- **All API calls in `src/services/api.js` (required)**: components and stores
  never call `fetch` directly
- **Loading and error states (required)** on every view that uses the API
- **Mobile-first (required)**: base styles target phones; media queries scale up
- **React Router**: page navigation
- **Plain CSS**: no UI framework
- **oxlint**: linting, as set up by the Vite template

The JWT is kept in `localStorage` so a refresh does not sign the user out. This
is simple but readable by injected scripts, so poems are always rendered as
plain text, never as HTML.

## Database

**PostgreSQL (required)**, run locally through Docker Compose or an existing
installation.

| Table | Purpose | Key constraint |
| --- | --- | --- |
| `users` | Accounts and public profiles | Unique email and username |
| `poems` | Title, body and author | Belongs to one user |
| `reactions` | Like or dislike | One per user and poem |
| `follows` | Who follows whom | Unique pair, no self-follow |
| `collections` | Named groups of poems | Belongs to one user |
| `collection_poems` | Poems in a collection | Unique pair |
| `poem_embeddings` | Search index for asking (phase 8) | One per poem |

## Automation

- **n8n (required)**, run locally through Docker Compose
- The workflow is a daily poem digest, triggered by a schedule at 08:00. It
  writes the poems of the last 24 hours to a Markdown file.
- The workflow runs against the app through its HTTP API, never by connecting to
  the database directly.
- The workflow's JSON export is committed in `automation/`. Tokens and passwords
  belong in n8n credentials, never in workflow nodes, so they stay out of the
  export.

## MCP server

- **Official MCP Python SDK** (`mcp`), in `backend/mcp_server.py`, over stdio
- **httpx**: its calls to the app's HTTP API. It never connects to the database
- Publishing signs in with `POETRY_EMAIL` and `POETRY_PASSWORD`, kept in
  `backend/.env`

## RAG

Everything runs locally and free, with no API key. English only.

- **Ollama** (`ollama/ollama:0.40.26`), run through Docker Compose
- **Search model:** `nomic-embed-text`, 768 numbers per poem, about 0.3 GB
- **Answering model:** `llama3.2:3b`, about 2 GB, runs without a graphics card
- **Index:** the `pgvector` extension, using the image
  `pgvector/pgvector:1.0.0-pg17-trixie` in place of `postgres:17`, and the
  `pgvector` Python package (0.5.1)
- The backend calls Ollama with `httpx`. No RAG framework.
- Tests use stand-ins for both models.

## Testing and CI

- **Unit tests (required)**: written with pytest for the backend logic of every
  phase, alongside the code they cover
- **Tests run in CI on every pull request (required)**, using GitHub Actions
- A pull request is merged only when its checks pass.

## Deployment

- **Terraform (required)**: all infrastructure is written as code in `infra/`,
  with nothing created by hand in the host's console
- **Every merge to `main` deploys (required)**, then a check of the live
  `/api/health` must return `200`
- Secrets are stored in GitHub Actions and the host, never in Git.
- The host is open, but it must have a Terraform provider.
- Terraform state and `.tfvars` files can contain secrets, so they are never
  committed.

## Project layout

```
backend/
  app/            main, config, database, models, schemas, routers
  alembic/        migrations
  tests/
  .env.example
frontend/
  src/            components, pages, stores, services/api.js
  .env.example
automation/       exported n8n workflow (JSON)
infra/            Terraform configuration
.github/          CI workflows
specs/            constitution, plus phases/ with one feature spec per phase
CLAUDE.md         agent rules
docker-compose.yml
README.md
```

## Configuration

Each app has a committed `.env.example`. Real `.env` files are git-ignored.

- `backend/.env`: `DATABASE_URL`, `TEST_DATABASE_URL`, `JWT_SECRET`, `JWT_EXPIRE_MINUTES`, `CORS_ORIGINS`, `OLLAMA_URL`, `POETRY_API_URL`, `POETRY_EMAIL`, `POETRY_PASSWORD`
- `frontend/.env`: `VITE_API_URL`

`README.md` holds the full instructions to run everything, and is updated in any
phase that changes them.

## Open decisions

Settle these at the start of the phase that needs them:

- **Deployment:** hosting target, and where Terraform state is stored
