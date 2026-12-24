# Agent rules

Poetry Platform: publish, discover and collect poems.

## Read first

Read specs/mission.md, tech-stack.md and roadmap.md before any work.

- `specs/mission.md`: what we are building, product rules and what is out of scope
- `specs/tech-stack.md`: required technologies and conventions
- `specs/roadmap.md`: the 10 phases and their steps

## Git: never push

Never run git push or gh pr create. The user does all pushing and PRs.

## Workflow

- Work on one phase at a time, in roadmap order.
- Before writing code for a phase, create its branch (`phase-NN-name`) and its
  feature spec in `specs/phases/NN-name/`: `requirements.md`, `plan.md` and
  `validation.md`.
- Commit after each roadmap step, then remind the user to push. Never commit
  directly to `main`.
- When every item in the phase's `validation.md` is checked, tell the user it is
  ready for a pull request. Each phase needs at least one.
- Tick off steps in `specs/roadmap.md` as they are finished.

## Code

- Do not over-engineer. Build only what the current phase needs.
- Do not replace a required technology. Ask before adding a dependency that is
  not in `tech-stack.md`, and record it there.
- Change the database only through Alembic migrations.
- Every backend feature comes with tests. Run them before committing.
- All frontend API calls go through `frontend/src/services/api.js`.
- Every view that uses the API handles loading and error states, mobile first.
- Never commit secrets. Add new settings to `.env.example` with placeholder
  values.
- Update `README.md` when the steps to run the project change.
