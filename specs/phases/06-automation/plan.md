# Phase 6: Plan

Branch: `phase-06-automation`. Each step is one commit. Numbers match the
roadmap.

## 6.1 Choose the workflow

- Commit this feature spec first.
- Record the workflow and its trigger in `tech-stack.md`

## 6.2 Add n8n to Docker Compose

- A pinned n8n image, its port bound to `127.0.0.1`, and a volume for its data
- The workflow reaches the backend on this computer at
  `http://host.docker.internal:8000`
- Time zone `Europe/Sarajevo`, and `automation/output/` mounted where n8n may
  write
- Ignore `automation/output/` in Git

## 6.3 Build the workflow

- Schedule and manual triggers, HTTP request, a Code node that selects and
  formats the poems, and a node that writes the file

## 6.4 Tests

- The workflow relies on the poem list being newest first, with authors, counts
  and `created_at` including its time zone. Add tests only for what is not
  already covered.

## 6.5 Export

- Keep the workflow in `automation/daily-digest.json` and check it for secrets.
  It is written by hand, because an n8n export includes the owner's name and
  email address
- Add import and run steps to `README.md`

## Finish

- Work through `validation.md`, then tick off phase 6 in the roadmap.
- The user pushes the branch and opens the pull request.
