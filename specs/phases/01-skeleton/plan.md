# Phase 1: Plan

Branch: `phase-01-skeleton`. Each step is one commit. Numbers match the roadmap.

## 1.1 Constitution

- Commit `specs/`, `CLAUDE.md` and this feature spec.

## 1.2 Backend

- Add a root `.gitignore` first, so `.env` and `.venv` can never be committed.
- `backend/requirements.txt`: FastAPI, Uvicorn, SQLAlchemy, psycopg,
  pydantic-settings, pytest, httpx
- `app/config.py`: settings from `.env`
- `app/database.py`: engine with a short connection timeout, and a session
  dependency
- `app/routers/health.py` and `app/main.py`: health endpoint, app and CORS
- `tests/test_health.py`: healthy, database down, and CORS cases. The database is
  replaced with a stand-in, so these run without PostgreSQL.
- `backend/.env.example`: `DATABASE_URL` and `CORS_ORIGINS`. The JWT settings are
  added in phase 3.

## 1.3 Database

- `docker-compose.yml`: `postgres:17`, port `5433:5432`, named volume, and a
  health check
- Local-only development credentials that match `backend/.env.example`

## 1.4 Frontend

- Create the Vite React app (JavaScript), remove the demo content, add Zustand
- `src/services/api.js`: one request helper that handles JSON, error statuses and
  network failures
- `src/stores/healthStore.js` and `src/pages/HomePage.jsx`: loading, healthy and
  error states with retry
- `frontend/.env.example`: `VITE_API_URL`

## 1.5 Setup

- Complete `.gitignore` for the frontend and for editor files
- README: prerequisites, first-time setup, running, tests, and common problems

## Finish

- Work through `validation.md`, then tick off phase 1 in the roadmap.
- The user pushes the branch and opens the pull request.
