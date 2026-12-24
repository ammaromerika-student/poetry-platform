# Phase 4: Requirements

## Goal

The API supports poems, reactions, profiles, follows and collections, with
validated input and owner-only changes. The frontend for them is phase 5.

## API

"Token" marks endpoints that need a signed-in user.

### Poems

| Endpoint | Token | Success | Errors |
| --- | --- | --- | --- |
| `GET /api/poems` | Optional | `200` with a page of poems, newest first | `422` |
| `GET /api/poems/{id}` | Optional | `200` with the poem | `404` |
| `POST /api/poems` | Yes | `201` with the poem | `401`, `422` |
| `PATCH /api/poems/{id}` | Owner | `200` with the poem | `401`, `403`, `404`, `422` |
| `DELETE /api/poems/{id}` | Owner | `204` | `401`, `403`, `404` |

`GET /api/poems` also accepts:

- `author`: a username, ignoring case. An unknown one gives an empty page.
- `q`: text to find in the title or body, ignoring case, at most 100
  characters. `%` and `_` are searched for as written.

### Reactions

| Endpoint | Token | Success | Errors |
| --- | --- | --- | --- |
| `PUT /api/poems/{id}/reaction` | Yes | `200` with the poem | `401`, `404`, `422` |
| `DELETE /api/poems/{id}/reaction` | Yes | `204` | `401`, `404` |

The `PUT` body is `{"reaction": "like"}` or `{"reaction": "dislike"}`. It sets
the reaction or switches it. Authors may react to their own poems.

### Profiles, follows and feed

| Endpoint | Token | Success | Errors |
| --- | --- | --- | --- |
| `GET /api/users/{username}` | Optional | `200` with the profile | `404` |
| `PUT /api/users/{username}/follow` | Yes | `200` with the profile | `401`, `404`, `422` yourself |
| `DELETE /api/users/{username}/follow` | Yes | `204` | `401`, `404` |
| `GET /api/feed` | Yes | `200` with a page of poems by followed users, newest first | `401` |

### Collections

| Endpoint | Token | Success | Errors |
| --- | --- | --- | --- |
| `GET /api/collections` | No | `200` with a page of collections, newest first; `owner` filters by username | `422` |
| `GET /api/collections/{id}` | No | `200` with the collection | `404` |
| `GET /api/collections/{id}/poems` | Optional | `200` with a page of its poems, in the order added | `401`, `404`, `422` |
| `POST /api/collections` | Yes | `201` with the collection | `401`, `422` |
| `PATCH /api/collections/{id}` | Owner | `200` with the collection | `401`, `403`, `404`, `422` |
| `DELETE /api/collections/{id}` | Owner | `204`; its poems are kept | `401`, `403`, `404` |
| `PUT /api/collections/{id}/poems/{poem_id}` | Owner | `200` with the collection | `401`, `403`, `404` |
| `DELETE /api/collections/{id}/poems/{poem_id}` | Owner | `204` | `401`, `403`, `404` |

Any list also returns `422` for a `limit` or `offset` out of range, and any
address returns `422` for an id too large for the database.

## Responses

- **Poem:** `id`, `title`, `body`, `author` (`username`), `created_at`,
  `updated_at`, `like_count`, `dislike_count` and `my_reaction` (`"like"`,
  `"dislike"`, or `null` when there is none or no one is signed in).
- **Profile:** `username`, `created_at`, `poem_count`, `follower_count`,
  `following_count` and `is_following` (`false` when signed out).
- **Collection:** `id`, `name`, `description`, `owner` (`username`),
  `created_at` and `poem_count`.
- **A page:** `{"items": [...], "total": n}`, where `total` counts every match.
  `limit` is 20 by default, from 1 to 100; `offset` is 0 or more.
- No response here contains an email or password hash.

## Input rules

| Field | Rule |
| --- | --- |
| Poem `title` | 1 to 200 characters; surrounding spaces are removed |
| Poem `body` | 1 to 1000 characters, not only spaces; line breaks and indentation are kept |
| Collection `name` | 1 to 100 characters; surrounding spaces are removed |
| Collection `description` | Optional, at most 500 characters; blank is stored as none |

- Null characters are rejected in all text.
- `PATCH` changes only the fields sent. Only `description` can be set to `null`.

## Out of scope

Frontend pages (phase 5), lists of followers and followed users, editing a
profile, reordering poems in a collection, and ranking search results. No
database changes are needed.

## Decisions

- **Users are addressed by username**, ignoring case; poems and collections by id.
- **Repeating a `PUT` or `DELETE` is not an error.** Following twice, clearing no
  reaction or adding a poem already in a collection leaves things as they are.
- **A bad token is always rejected**, even where the token is optional, so an
  expired log in is noticed rather than silently treated as a visitor.
- **The 1000 character body limit is enforced by the API only**, not the database.
- **Collection names need not be unique.**
