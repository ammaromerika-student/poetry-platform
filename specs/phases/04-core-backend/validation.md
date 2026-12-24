# Phase 4: Validation checklist

The pull request is ready when every item is checked.

## Poems

- [ ] The list is newest first, paginated, and reports the total
- [ ] `author` and `q` filter the list, ignoring case; `%` and `_` are literal
- [ ] A signed-in user can create, update and delete their own poem
- [ ] Changing someone else's poem returns `403`
- [ ] A body of 1000 characters is accepted and 1001 returns `422`

## Reactions

- [ ] A reaction can be set, switched and cleared, and the counts follow
- [ ] `my_reaction` shows only the signed-in user's own reaction

## Profiles, follows and feed

- [ ] A profile shows the right counts and `is_following`
- [ ] Follow and unfollow work, and following yourself returns `422`
- [ ] The feed holds only followed users' poems, newest first

## Collections

- [ ] Collections can be listed, read, created, updated and deleted
- [ ] Only the owner can change a collection or its poems
- [ ] Any poem can be added, appears at most once, and can be removed
- [ ] Deleting a collection keeps its poems

## Every endpoint

- [ ] The statuses match `requirements.md`, including `401`, `404` and `422`
- [ ] A bad token returns `401` even where the token is optional
- [ ] No response contains another user's email or any password hash

## Tests and setup

- [ ] `pytest` passes, including the earlier phases' tests
- [ ] No new dependency or migration, or it is recorded and tested
- [ ] Phase 4 is ticked off in the roadmap
