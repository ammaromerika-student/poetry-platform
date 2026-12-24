# Phase 3: Validation checklist

The pull request is ready when every item is checked.

## API

- [x] Registering returns `201`, and the password is stored only as a hash
- [x] A taken username or email returns `409`, ignoring upper and lower case
- [x] Input that breaks the rules in `requirements.md` returns `422`
- [x] Log in returns a token, ignoring the case of the email
- [x] A wrong password and an unknown email return the same `401`
- [x] `GET /api/auth/me` returns the signed-in user
- [x] It returns `401` for a missing, malformed, wrongly signed or expired token,
      and for a deleted user
- [x] No response contains a password or hash

## Frontend

- [x] A new user can register and is then signed in
- [x] A sample user can log in and log out
- [x] A refresh keeps the user signed in
- [x] `/account` sends a signed-out visitor to log in, then back
- [x] An expired or altered token signs the user out
- [x] Forms show loading and error states, including when the server is down
- [x] The pages work at phone width

## Tests and setup

- [x] `pytest` passes, including the earlier phases' tests
- [x] `npm run lint` and `npm run build` pass
- [x] No secret is committed; `.env.example` has placeholder values
- [x] Following the README in a fresh clone runs the app with log in working
- [x] Phase 3 is ticked off in the roadmap
