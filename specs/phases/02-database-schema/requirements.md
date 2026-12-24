# Phase 2: Requirements

## Goal

All tables exist, created only by migrations. The database itself enforces the
product rules, and one command fills it with sample data.

## Tables

Every `id` is an integer primary key. Every table has a `created_at` time with
time zone, set by the database.

| Table | Columns | Rules |
| --- | --- | --- |
| `users` | `id`, `username` (30), `email` (254), `password_hash` | Username and email are unique, ignoring upper and lower case |
| `poems` | `id`, `author_id`, `title` (200), `body`, `updated_at` | Belongs to a user |
| `reactions` | `user_id`, `poem_id`, `is_like` | Primary key is user and poem, so one reaction each |
| `follows` | `follower_id`, `followed_id` | Primary key is the pair; following yourself is rejected |
| `collections` | `id`, `owner_id`, `name` (100), `description` (500, optional) | Belongs to a user |
| `collection_poems` | `collection_id`, `poem_id` | Primary key is the pair, so a poem appears once |

Columns used to look up related rows are indexed.

## Relationships

The assignment asks for at least 5 tables, including users, with at least one
one-to-many and one many-to-many relationship. This phase has 6 tables.

- **One-to-many:** a user has many poems, and a user has many collections.
- **Many-to-many:** collections and poems, through `collection_poems`; users and
  the users they follow, through `follows`; users and the poems they react to,
  through `reactions`.

## What happens on delete

| Deleted | Also removed | Kept |
| --- | --- | --- |
| Poem | Its reactions, and its place in collections | The collections |
| Collection | Its list of poems | The poems |
| User | Their poems, reactions, follows and collections | Everything else |

## Seed data

- One command adds a few users, poems, reactions, follows and collections.
- It stops without changing anything if the database already has users.
- All sample users share one password, given in the README, so they can log in
  from phase 3. It is stored as a hash, like any other.
- The sample poems are written for this project, so there are no copyright
  questions.

## Out of scope

API endpoints and Pydantic schemas for these tables (phases 3 and 4), and any
frontend change.

## Decisions

- **Rules live in the database**, not only in the API, so no later feature, such
  as the MCP server, can break them.
- **Tests use a real PostgreSQL database**, `poetry_test`, separate from the
  development one. They never touch development data.
- **Seed data is for development only.** Its password is public, so it must never
  be loaded into the live app.
- **Profiles stay minimal.** A profile is the username plus that user's poems and
  collections: no bio or display name.
- **Collections have no `updated_at`.** Only poems track when they were edited.
