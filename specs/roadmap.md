# Roadmap

The project is built in 10 phases, in order. Each phase is split into very small
steps, and each step ends in at least one commit.

## Rules for every phase

- **Its own feature spec**, written before any code, in `specs/phases/`:

  ```
  specs/phases/01-skeleton/
    requirements.md   what the phase must deliver
    plan.md           the steps to build it
    validation.md     checklist proving it is done
  ```

- **Its own branch**, named after the spec folder, such as `phase-01-skeleton`.
- **At least one pull request**, merged into `main` only when every item in
  `validation.md` is checked. The finished repository has at least 10 merged
  pull requests.
- **Commit as you work.** The agent commits; the user pushes regularly and opens
  the pull requests. Never push the whole project at the end.
- **Tests for its backend logic**, in every phase that adds any, including
  automation, MCP and RAG.

## Assignment requirements

Every minimum requirement, and where it is met. Checked again in step 10.4.

| Area | Minimum | Phase |
| --- | --- | --- |
| Process | Constitution; one spec, branch and pull request per phase; steady commits | All |
| Database | At least 5 tables including users; a one-to-many and a many-to-many relationship; changes only through migrations | 2 |
| Authentication | Register, log in, log out; hashed passwords; protected endpoints and pages | 3 |
| Core features | Create, read, update and delete for the main entities, from React through the API to PostgreSQL; validated input | 4, 5 |
| Pull requests | At least 10 merged, at least one per phase | All |
| Unit tests | Tests for the backend logic of every phase, all passing in CI | All, 9 |
| n8n | At least 1 workflow connected to the app by webhook or schedule | 6 |
| MCP | At least 3 tools, at least one a write, shown working from an agent | 7 |
| RAG | An ask feature that answers from the app's data and shows its sources | 8 |
| Deployment | Public URL; Terraform; no secrets in git; CI tests every pull request, deploys every merge, then checks a health endpoint | 9 |
| Documentation | README with the live URL, how to run it locally, run the tests and connect the MCP server | 1, 7, 9, 10 |

## Phase 1: Constitution and skeleton

- [x] 1.1 Constitution: mission, tech stack, roadmap and agent rules (`CLAUDE.md`)
- [x] 1.2 Backend: FastAPI app, settings, CORS, `GET /api/health`, `.env.example`
- [x] 1.3 Database: PostgreSQL in Docker Compose
- [x] 1.4 Frontend: Vite React app, `services/api.js`, `.env.example`; shows API health
- [x] 1.5 `.gitignore`, and README instructions to run everything

**Done when** mission, tech stack, roadmap and agent rules are committed; the
backend, React app and PostgreSQL run locally; and the health endpoint answers.

## Phase 2: Database schema

- [x] 2.1 SQLAlchemy and Alembic setup, with a test database
- [x] 2.2 Users and poems
- [x] 2.3 Reactions and follows
- [x] 2.4 Collections and collection poems
- [x] 2.5 Seed script with sample users, poems and collections
- [ ] 2.6 Tests for constraints: duplicates, self-follows and cascading deletes

**Done when** all tables are created by migrations, with seed data and tests.

## Phase 3: Authentication

- [ ] 3.1 Register, with hashed passwords
- [ ] 3.2 Log in, returning a JWT
- [ ] 3.3 Protected routes, starting with `GET /api/auth/me`
- [ ] 3.4 Minimal register and log in pages, an auth store, and log out
- [ ] 3.5 Protected page: an account page that sends signed-out visitors to log in
- [ ] 3.6 Tests, including duplicate accounts and invalid or expired tokens

**Done when** users can register, log in and log out; protected endpoints reject
requests without a valid token; protected pages need a login; and tests pass.

## Phase 4: Core backend

- [ ] 4.1 Read poems: paginated list and detail
- [ ] 4.2 Write poems: create, update, delete, owner only
- [ ] 4.3 Reactions: set, switch and clear, with counts on poems
- [ ] 4.4 Profiles and follows, with a feed of followed users' poems
- [ ] 4.5 Collections: create, read, update, delete, owner only
- [ ] 4.6 Add poems to and remove them from collections

**Done when** the endpoints for all main entities are validated and tested. Each
step includes its own tests.

## Phase 5: Core frontend

Every page handles loading, empty and error states, and is checked at phone width.

- [ ] 5.1 App shell: routing, navigation, base styles
- [ ] 5.2 Browse and read poems
- [ ] 5.3 Create, edit and delete poems
- [ ] 5.4 Like and dislike
- [ ] 5.5 Profiles, follow button and following feed
- [ ] 5.6 Collections: list, detail, create, edit, delete
- [ ] 5.7 Add a poem to a collection from the poem page
- [ ] 5.8 Protect every page that needs an account, such as the poem and collection forms

**Done when** React pages for all main entities work using the API.

## Phase 6: Automation (n8n)

- [ ] 6.1 Choose the workflow and its trigger, a webhook or a schedule, and record
  both in `tech-stack.md`
- [ ] 6.2 Add n8n to Docker Compose and connect it to the app
- [ ] 6.3 Build the workflow
- [ ] 6.4 Tests for any backend code the workflow relies on
- [ ] 6.5 Export it to `automation/` without secrets, with import steps in the README

**Done when** the workflow runs against the app and its export is committed.

## Phase 7: MCP server

- [ ] 7.1 Choose the server library and authentication; record both in `tech-stack.md`
- [ ] 7.2 Search poems tool
- [ ] 7.3 Read poem tool
- [ ] 7.4 Create poem tool, as a signed-in user
- [ ] 7.5 Tests for every tool, including that writes need a signed-in user
- [ ] 7.6 Connect an agent such as Claude Code, with setup steps in the README and
  proof of it working in the phase's `validation.md`

**Done when** at least 3 tools, one of them a write, work from an agent.

## Phase 8: RAG

- [ ] 8.1 Choose the RAG stack and record it in `tech-stack.md`
- [ ] 8.2 Index existing poems, and keep creates, edits and deletes in sync
- [ ] 8.3 Ask endpoint: answers with sources, and says so when nothing relevant exists
- [ ] 8.4 Ask page, with links to the source poems
- [ ] 8.5 Ask tool in the MCP server
- [ ] 8.6 Tests for indexing, retrieval and sources, without calling a paid service

**Done when** the ask feature answers with sources, and tests pass.

## Phase 9: Deployment and CI/CD

- [ ] 9.1 CI: run linting and all tests on every pull request
- [ ] 9.2 Choose a host and record it in `tech-stack.md`
- [ ] 9.3 Terraform for all hosting, in `infra/`
- [ ] 9.4 CD: deploy every merge to `main`, then check the live health endpoint and
  fail if it does not return `200`
- [ ] 9.5 Confirm no secret is in the Git history; add the live URL to the README

**Done when** Terraform creates the hosting; CI tests every pull request,
deploys every merge and checks its health; and the live URL works.

## Phase 10: Final polish

- [ ] 10.1 Follow the README from a fresh clone and fix any gaps. It covers the live
  URL, running locally, running the tests and connecting the MCP server
- [ ] 10.2 Test every feature on the live URL, at phone and desktop widths
- [ ] 10.3 Fix all known bugs
- [ ] 10.4 Check every row of the assignment requirements table, including at least 10
  merged pull requests and a spec for every phase

**Done when** the README is complete, all checks are green and there are no known
bugs.
