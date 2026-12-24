# Phase 1: Validation checklist

The pull request is ready when every item is checked.

## Constitution

- [ ] Mission, tech stack, roadmap and `CLAUDE.md` are committed

## Backend and database

- [ ] `docker compose up -d` starts PostgreSQL, and it reports healthy
- [ ] `GET /api/health` returns `200` with `"database": "ok"`
- [ ] With PostgreSQL stopped, it returns `503` within a few seconds, and the
      response reveals no connection details
- [ ] A request from the frontend's origin gets a CORS header; one from another
      origin does not
- [ ] `pytest` passes

## Frontend

- [ ] The page shows that the API and database are healthy
- [ ] With the API stopped, the page shows a clear error, and retry works once the
      API is back
- [ ] A loading state appears while the request is in progress
- [ ] The page is usable at 375 px wide
- [ ] `fetch` is used only in `src/services/api.js`
- [ ] `npm run build` and `npm run lint` succeed

## Setup

- [ ] Following only the README in a fresh clone gets everything running
- [ ] No `.env` file, password or generated folder is committed, apart from the
      local development defaults in the example files and `docker-compose.yml`
- [ ] Phase 1 is ticked off in the roadmap
