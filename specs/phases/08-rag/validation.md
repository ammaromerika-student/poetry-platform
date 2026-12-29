# Phase 8: Validation checklist

The pull request is ready when every item is checked.

## Index

- [x] The command indexes the existing poems
- [x] Created, edited and deleted poems are reflected in answers
- [x] Publishing works with Ollama stopped

## Asking

- [x] A visitor gets an answer with sources that link to the poems
- [x] A question with no relevant poem says so, with no sources
- [x] With Ollama stopped, the page shows a clear error
- [x] The Ask page works at 360px and at desktop width
- [x] An agent can ask through the MCP server

## Tests and setup

- [x] `pytest` passes without Ollama running
- [x] `npm run lint` and `npm run build` pass
- [x] The README explains how to get the models and build the index
- [x] Phase 8 is ticked off in the roadmap

The visitor, stopped Ollama, screen size and agent checks were done by hand and
reported as passing by the user on 2026-12-29.
