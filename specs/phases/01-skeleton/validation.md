# Phase 1: Validation checklist

The pull request is ready when every item is checked.

## Constitution

- [x] Mission, tech stack, roadmap and `CLAUDE.md` are committed

## Backend and database

- [x] `docker compose up -d` starts PostgreSQL, and it reports healthy
- [x] `GET /api/health` returns `200` with `"database": "ok"`
- [x] With PostgreSQL stopped, it returns `503` within a few seconds, and the
      response reveals no connection details
- [x] A request from the frontend's origin gets a CORS header; one from another
      origin does not
- [x] `pytest` passes

## Frontend

- [x] The page shows that the API and database are healthy
- [x] With the API stopped, the page shows a clear error, and retry works once the
      API is back
- [x] A loading state appears while the request is in progress
- [x] The page is usable at 375 px wide
- [x] `fetch` is used only in `src/services/api.js`
- [x] `npm run build` and `npm run lint` succeed

## Setup

- [x] Following only the README in a fresh clone gets everything running
- [x] No `.env` file, password or generated folder is committed, apart from the
      local development defaults in the example files and `docker-compose.yml`
- [x] Phase 1 is ticked off in the roadmap
