# Phase 3: Plan

Branch: `phase-03-authentication`. Each step is one commit. Numbers match the
roadmap. Each backend step includes its tests.

## 3.1 Register

- Commit this feature spec first.
- `app/schemas.py`: request and response schemas
- `app/routers/auth.py`: `POST /api/auth/register`, reusing `hash_password`
- The database's unique indexes decide duplicates, so two requests at once cannot
  both succeed.
- Tests

## 3.2 Log in

- Add PyJWT to `requirements.txt`
- `JWT_SECRET` and `JWT_EXPIRE_MINUTES` in settings, `.env.example`, the test
  setup and the README
- `app/security.py`: check a password, create a token
- `POST /api/auth/login`, and tests

## 3.3 Protected routes

- `app/dependencies.py`: a `current_user` dependency that reads the bearer token.
  Phase 4 reuses it.
- `GET /api/auth/me`, and tests

## 3.4 Register and log in pages

- Add React Router
- `services/api.js`: register, log in and "me" calls, sending the token
- `stores/authStore.js`: the token and user, restored after a refresh; log out
- Register and log in pages, and a minimal header

## 3.5 Account page

- A reusable protected route, and the account page

## 3.6 Remaining tests

- The full register, log in and "me" flow, and any case in `validation.md` not
  yet covered
- README: what can now be done with the sample users

## Finish

- Work through `validation.md`, then tick off phase 3 in the roadmap.
- The user pushes the branch and opens the pull request.
