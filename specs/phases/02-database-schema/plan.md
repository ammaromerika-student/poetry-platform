# Phase 2: Plan

Branch: `phase-02-database-schema`. Each step is one commit. Numbers match the
roadmap.

## 2.1 SQLAlchemy and Alembic setup

- Commit this feature spec first.
- Add Alembic to `requirements.txt`.
- `app/models.py`: the shared base class, with consistent constraint names
- `alembic/`: reads the database address from the app's settings
- `TEST_DATABASE_URL` in `.env.example`
- `tests/conftest.py`: creates `poetry_test` if it is missing, applies the
  migrations once, and undoes each test's changes. It refuses to run against a
  database whose name does not end in `_test`.
- The existing health tests keep working without a database.

## 2.2 Users and poems

- Models, first migration, and tests for unique usernames and emails

## 2.3 Reactions and follows

- Models, second migration, and tests for one reaction per poem, no duplicate
  follows and no self-follows

## 2.4 Collections and collection poems

- Models, third migration, and tests for a poem appearing once per collection

## 2.5 Seed script

- Add pwdlib (Argon2) to `requirements.txt`, and `app/security.py` with a function
  to hash passwords. Phase 3 reuses it.
- `app/seed.py`, run with `python -m app.seed`
- Tests: it fills an empty database, and changes nothing the second time

## 2.6 Constraint tests

- Tests for every row of the delete table in `requirements.md`
- Tests that migrations roll back to empty and apply again, and that the models
  match the migrations
- README: how to migrate, seed and run the tests

## Finish

- Work through `validation.md`, then tick off phase 2 in the roadmap.
- The user pushes the branch and opens the pull request.
