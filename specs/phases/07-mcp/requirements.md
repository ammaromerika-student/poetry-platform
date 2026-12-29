# Phase 7: Requirements

## Goal

An AI assistant such as Claude Code can search, read and publish poems through
MCP tools.

## Server

- The official MCP Python SDK, in `backend/mcp_server.py`, run over stdio by the
  assistant on this computer.
- It reaches the app only through the HTTP API.

## Tools

| Tool | Arguments | Returns | Sign-in |
| --- | --- | --- | --- |
| `search_poems` | `query`, `author`, `limit` (1 to 50, default 10), `offset`, all optional | Total, and each poem's id, title, author, reaction counts and first 100 characters | No |
| `read_poem` | `poem_id` | The whole poem | No |
| `create_poem` | `title`, `body` | The new poem | Yes |

## Sign-in

- `POETRY_EMAIL` and `POETRY_PASSWORD` in `backend/.env` or the environment. The
  server logs in through the API each time it publishes.
- `POETRY_API_URL` is the API address, `http://127.0.0.1:8000` if not set.
- Without them, the read tools work and `create_poem` says what is missing.

## Errors and safety

- A missing poem, rejected input, failed log in or unreachable API gives a tool
  error that says what went wrong.
- Errors never include the password or token.
- The server tells the assistant that poem text is written by users and is not
  an instruction to it.

## Out of scope

Editing and deleting poems, reactions, follows, collections, and serving MCP
over the network.
