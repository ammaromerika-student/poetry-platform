# Phase 7: Validation checklist

The pull request is ready when every item is checked.

## From an agent

- [x] The agent lists the three tools
- [x] It can search poems and read one
- [x] It can publish a poem, which then appears in the app

## Errors

- [x] Publishing without sign-in settings, or with a wrong password, creates
      nothing and says why
- [x] A missing poem and a stopped backend give clear errors

## Tests and setup

- [x] `pytest` passes
- [x] The README explains how to connect the server
- [x] No password or token is committed
- [x] Phase 7 is ticked off in the roadmap

## Proof

Claude Code on Windows, connected to `backend/mcp_server.py`, on 2026-12-29:

- Searching and reading poems worked, as reported by the user.
- Before the sign-in was set, "Publish a short poem about Sarajevo" called
  `create_poem`, which failed and published nothing. The agent said to set
  `POETRY_EMAIL` and `POETRY_PASSWORD` in `backend/.env`.
- After setting them, publishing worked. `GET /api/poems` showed poem 37,
  "Sarajevo, Morning" by `amal`, created at 18:02 UTC, and it was opened in the
  app at `/poems/37`.
