# Phase 3: Requirements

## Goal

Users can register, log in and log out. The API rejects protected requests
without a valid token, and the app keeps signed-out visitors off protected pages.

## API

| Endpoint | Body | Success | Errors |
| --- | --- | --- | --- |
| `POST /api/auth/register` | `username`, `email`, `password` | `201` with the new user | `409` username or email taken, `422` invalid input |
| `POST /api/auth/login` | `email`, `password` (JSON) | `200` with `access_token` and `token_type` | `401` wrong email or password, `422` invalid input |
| `GET /api/auth/me` | none; needs a token | `200` with the signed-in user | `401` missing, invalid or expired token |

A user is returned as `id`, `username`, `email` and `created_at`, never with the
password or its hash. These responses go only to the account's owner.

## Input rules

| Field | Rule |
| --- | --- |
| `username` | 3 to 30 characters: letters, digits and underscores |
| `email` | Looks like `name@domain.tld`, at most 254 characters; stored in lower case |
| `password` | 8 to 128 characters |

Usernames and emails are unique ignoring upper and lower case, and log in ignores
the case of the email.

## Tokens

- A JWT signed with HS256, holding the user's id and an expiry time.
- It lasts `JWT_EXPIRE_MINUTES`, 60 by default.
- `JWT_SECRET` is required and at least 32 characters. The app does not start
  without it.
- A token for a user who no longer exists is rejected.

## Frontend

- Routes: `/` (the current health page), `/register`, `/login` and `/account`.
- Registering logs the new user in.
- A minimal header links to log in and register, or shows the username with
  links to the account page and to log out.
- `/account` shows the username and email. A signed-out visitor is sent to
  `/login`, and returns to `/account` after logging in.
- The token is kept in `localStorage`, so a refresh keeps the user signed in. A
  rejected token signs the user out.
- Forms show loading and error states, and work at phone width.

## Out of scope

Password reset, email verification, refresh tokens, editing or deleting an
account, social login, and the app's full navigation and styling (phase 5).

## Decisions

- **Log out happens in the browser**, by forgetting the token. The server keeps
  no list of tokens, so a copied token works until it expires.
- **Email format is checked with a simple pattern**, which avoids adding the
  `email-validator` dependency.
- **Wrong email and wrong password give the same message**, so log in does not
  reveal which emails have accounts. Registration does say an email is taken.
