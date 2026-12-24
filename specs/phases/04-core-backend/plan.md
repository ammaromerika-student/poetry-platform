# Phase 4: Plan

Branch: `phase-04-core-backend`. Each step is one commit. Numbers match the
roadmap. Every step includes its tests.

## 4.1 Read poems

- Commit this feature spec first.
- `app/dependencies.py`: an optional current user, and `limit`/`offset`
- `app/schemas.py`: poem and page responses
- `app/routers/poems.py`: list, with `author` and `q`, and detail
- Counts and `my_reaction` come from the database in a fixed number of queries,
  not one per poem.

## 4.2 Write poems

- Create, update and delete, with one owner check

## 4.3 Reactions

- Set, switch and clear

## 4.4 Profiles, follows and feed

- `app/routers/users.py`: profile, follow and unfollow
- `app/routers/feed.py`: the feed, reusing the poem list

## 4.5 Collections

- `app/routers/collections.py`: list, detail, create, update and delete

## 4.6 Poems in collections

- Add, remove and list a collection's poems

## Finish

- Work through `validation.md`, then tick off phase 4 in the roadmap.
- The user pushes the branch and opens the pull request.
