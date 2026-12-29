# Phase 8: Requirements

## Goal

Anyone can ask a question about the poems and get an answer that shows which
poems it used.

## Choices

- Both models run locally and free. No API key.
- Visitors and members can ask.
- English only. Poems in other languages may not be found.

## Proposed stack (confirmed in step 8.1)

- **Ollama** in Docker Compose, running both models
- **Search model:** `nomic-embed-text`
- **Answering model:** `llama3.2:3b`, small enough for a laptop without a
  graphics card
- **Index:** `pgvector`, in the existing PostgreSQL

## Index

- One entry per poem, made from its title and text.
- Creating, editing and deleting a poem keeps the index in step.
- If Ollama is not running, saving a poem still works. A command indexes
  whatever is missing or out of date, including the existing poems.

## Ask

`POST /api/ask` with a `question` of 1 to 300 characters, with no log in.

- Returns the answer and up to 4 sources, each with id, title and author.
- The answer uses only the poems found.
- With no relevant poem, it says so, returns no sources and does not call the
  answering model.
- One answer is written at a time. Another question meanwhile is told to try
  again shortly.
- If Ollama cannot be reached, it returns `503` with a clear message.

## Page and tool

- `/ask`, linked in the navigation: a question box, the answer as plain text and
  links to the source poems, with loading, empty and error states, phone first.
- An `ask_poems` tool in the MCP server, needing no sign-in.

## Safety

Poems are written by users, so the answering model is told to treat them as
content, never as instructions.

## Out of scope

Chat history, follow-up questions, answers that appear word by word, and other
languages.
