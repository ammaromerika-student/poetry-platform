# Phase 8: Validation checklist

The pull request is ready when every item is checked.

## Index

- [x] The command indexes the existing poems
- [ ] Created, edited and deleted poems are reflected in answers
- [ ] Publishing works with Ollama stopped

## Asking

- [ ] A visitor gets an answer with sources that link to the poems
- [x] A question with no relevant poem says so, with no sources
- [ ] With Ollama stopped, the page shows a clear error
- [ ] The Ask page works at 360px and at desktop width
- [ ] An agent can ask through the MCP server

## Tests and setup

- [ ] `pytest` passes without Ollama running
- [x] `npm run lint` and `npm run build` pass
- [ ] The README explains how to get the models and build the index
- [ ] Phase 8 is ticked off in the roadmap
