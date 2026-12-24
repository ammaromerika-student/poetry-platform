# Phase 2: Validation checklist

The pull request is ready when every item is checked.

## Migrations

- [ ] `alembic upgrade head` creates all six tables in an empty database
- [ ] The one-to-many and many-to-many relationships work from the models
- [ ] `alembic downgrade base` removes them, and upgrading again works
- [ ] `alembic check` finds no difference between the models and the migrations
- [ ] Tables are created only by migrations, never by the app at startup

## Rules enforced by the database

- [ ] Duplicate usernames and emails are rejected, ignoring upper and lower case
- [ ] A second reaction by the same user on the same poem is rejected
- [ ] Duplicate follows and self-follows are rejected
- [ ] The same poem cannot be added to a collection twice
- [ ] Deleting a poem, collection or user removes and keeps exactly what
      `requirements.md` says

## Seed data

- [ ] `python -m app.seed` fills an empty, migrated database
- [ ] Running it again changes nothing and says why
- [ ] Passwords are stored only as hashes

## Tests and setup

- [ ] `pytest` passes, including the phase 1 tests
- [ ] Running the tests leaves the development database unchanged
- [ ] The tests refuse to run against a database not named `..._test`
- [ ] The app from phase 1 still works
- [ ] Following only the README in a fresh clone sets up the database with seed data
- [ ] Phase 2 is ticked off in the roadmap
