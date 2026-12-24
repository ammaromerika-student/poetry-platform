# Phase 2: Validation checklist

The pull request is ready when every item is checked.

## Migrations

- [x] `alembic upgrade head` creates all six tables in an empty database
- [x] The one-to-many and many-to-many relationships work from the models
- [x] `alembic downgrade base` removes them, and upgrading again works
- [x] `alembic check` finds no difference between the models and the migrations
- [x] Tables are created only by migrations, never by the app at startup

## Rules enforced by the database

- [x] Duplicate usernames and emails are rejected, ignoring upper and lower case
- [x] A second reaction by the same user on the same poem is rejected
- [x] Duplicate follows and self-follows are rejected
- [x] The same poem cannot be added to a collection twice
- [x] Deleting a poem, collection or user removes and keeps exactly what
      `requirements.md` says

## Seed data

- [x] `python -m app.seed` fills an empty, migrated database
- [x] Running it again changes nothing and says why
- [x] Passwords are stored only as hashes

## Tests and setup

- [x] `pytest` passes, including the phase 1 tests
- [x] Running the tests leaves the development database unchanged
- [x] The tests refuse to run against a database not named `..._test`
- [x] The app from phase 1 still works
- [x] Following only the README in a fresh clone sets up the database with seed data
- [x] Phase 2 is ticked off in the roadmap
