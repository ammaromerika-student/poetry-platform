# Phase 3: Validation checklist

The pull request is ready when every item is checked.

## API

- [ ] Registering returns `201`, and the password is stored only as a hash
- [ ] A taken username or email returns `409`, ignoring upper and lower case
- [ ] Input that breaks the rules in `requirements.md` returns `422`
- [ ] Log in returns a token, ignoring the case of the email
- [ ] A wrong password and an unknown email return the same `401`
- [ ] `GET /api/auth/me` returns the signed-in user
- [ ] It returns `401` for a missing, malformed, wrongly signed or expired token,
      and for a deleted user
- [ ] No response contains a password or hash

## Frontend

- [ ] A new user can register and is then signed in
- [ ] A sample user can log in and log out
- [ ] A refresh keeps the user signed in
- [ ] `/account` sends a signed-out visitor to log in, then back
- [ ] An expired or altered token signs the user out
- [ ] Forms show loading and error states, including when the server is down
- [ ] The pages work at phone width

## Tests and setup

- [ ] `pytest` passes, including the earlier phases' tests
- [ ] `npm run lint` and `npm run build` pass
- [ ] No secret is committed; `.env.example` has placeholder values
- [ ] Following the README in a fresh clone runs the app with log in working
- [ ] Phase 3 is ticked off in the roadmap
