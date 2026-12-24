# Phase 4: Validation checklist

The pull request is ready when every item is checked.

## Poems

- [x] The list is newest first, paginated, and reports the total
- [x] `author` and `q` filter the list, ignoring case; `%` and `_` are literal
- [x] A signed-in user can create, update and delete their own poem
- [x] Changing someone else's poem returns `403`
- [x] A body of 1000 characters is accepted and 1001 returns `422`

## Reactions

- [x] A reaction can be set, switched and cleared, and the counts follow
- [x] `my_reaction` shows only the signed-in user's own reaction

## Profiles, follows and feed

- [x] A profile shows the right counts and `is_following`
- [x] Follow and unfollow work, and following yourself returns `422`
- [x] The feed holds only followed users' poems, newest first

## Collections

- [x] Collections can be listed, read, created, updated and deleted
- [x] Only the owner can change a collection or its poems
- [x] Any poem can be added, appears at most once, and can be removed
- [x] Deleting a collection keeps its poems

## Every endpoint

- [x] The statuses match `requirements.md`, including `401`, `404` and `422`
- [x] A bad token returns `401` even where the token is optional
- [x] No response contains another user's email or any password hash

## Tests and setup

- [x] `pytest` passes, including the earlier phases' tests
- [x] No new dependency or migration, or it is recorded and tested
- [x] Phase 4 is ticked off in the roadmap
