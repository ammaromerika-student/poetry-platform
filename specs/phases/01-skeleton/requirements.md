# Phase 1: Requirements

## Goal

A running skeleton: the React app, the API and PostgreSQL all start locally, and
the page shows that they can reach each other.

## In scope

1. **Constitution:** mission, tech stack, roadmap and agent rules are committed.
2. **Backend**
   - FastAPI app with settings read from `backend/.env`
   - CORS allows only the origins in `CORS_ORIGINS`
   - `GET /api/health` checks the database with a simple query:

   | Database | Status | Body |
   | --- | --- | --- |
   | Reachable | `200` | `{"status": "ok", "database": "ok"}` |
   | Unreachable | `503` | `{"status": "error", "database": "unavailable"}` |

3. **Database:** PostgreSQL 17 in Docker Compose, with data kept in a volume
4. **Frontend**
   - Vite React app with one page showing the API health
   - The page has loading, healthy and error states, and a retry button
   - The request goes through `src/services/api.js`, with state in a Zustand store
5. **Setup:** `.env.example` for both apps, `.gitignore`, and README instructions
   for Windows, macOS and Linux

## Out of scope

Tables and migrations (phase 2), accounts (phase 3), page routing and visual
design (phase 5), CI (phase 9).

## Decisions

- **Database port 5433.** Docker publishes PostgreSQL on 5433, because a local
  PostgreSQL installation often already uses 5432.
- **Health reports the database.** An API that cannot reach its database is not
  healthy, so it returns `503` rather than `200`.
- **Errors reveal no detail.** The response never includes the database address
  or the exception. Those go to the server log.
