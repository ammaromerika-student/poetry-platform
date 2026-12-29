# Phase 6: Validation checklist

The pull request is ready when every item is checked.

## Workflow

- [x] `docker compose up -d --wait` starts the database and n8n
- [x] A manual run writes a digest with the poems of the last 24 hours only
- [x] A scheduled run writes a digest without anyone starting it
- [x] With no new poems, the digest says so
- [x] With the backend stopped, the run fails and writes no file
- [x] Indented poems keep their layout in the digest

## Export and setup

- [ ] `automation/daily-digest.json` imports into a fresh n8n and runs
- [ ] The export contains no secrets
- [ ] The README explains how to import and run it
- [x] Digest files are ignored by Git

## Tests

- [x] `pytest` passes
- [ ] Phase 6 is ticked off in the roadmap
