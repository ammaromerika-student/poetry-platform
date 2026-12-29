# Phase 6: Requirements

## Goal

n8n builds a daily digest of the newest poems, using only the public API.

## Workflow

| Part | Choice |
| --- | --- |
| Trigger | A schedule: every day at 08:00, Sarajevo time. It can also be run by hand |
| Input | `GET /api/poems?limit=100`, newest first, with no log in |
| Selection | Poems created in the 24 hours before the run |
| Output | A Markdown file, `automation/output/digest-YYYY-MM-DD.md` |

## Digest contents

- A heading with the date, and the number of new poems.
- For each poem, newest first: title, author, like and dislike counts, a link to
  it in the app, and the full text with line breaks and indentation kept.
- With no new poems, the file is still written and says so.
- If all 100 poems fetched are new, the file says only the newest 100 are shown.
- Running twice on one day replaces that day's file.

## Behaviour and safety

- If the API cannot be reached, the run fails in n8n and writes no file.
- n8n is reachable from this computer only.
- The export holds no tokens or passwords. The workflow needs none.
- Digest files are not committed.

## Out of scope

Sending the digest by email or chat, choosing poems per user, and running n8n on
the live host.
