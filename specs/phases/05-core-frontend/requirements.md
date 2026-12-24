# Phase 5: Requirements

## Goal

Visitors and members can use everything the phase 4 API offers from the React
app, on a phone first.

## Pages

"Login" marks pages that send a signed-out visitor to log in.

| Path | Login | Shows |
| --- | --- | --- |
| `/` | No | Tabs "All" and "Following"; a search box on "All" |
| `/poems/:id` | No | One poem, with reactions and "add to collection" |
| `/poems/new` | Yes | Form to write a poem |
| `/poems/:id/edit` | Yes | Form to edit your poem |
| `/users/:username` | No | Profile, follow button, their poems and collections |
| `/collections` | No | All collections |
| `/collections/:id` | No | A collection and its poems |
| `/collections/new` | Yes | Form to create a collection |
| `/collections/:id/edit` | Yes | Form to edit your collection |
| `/login`, `/register`, `/account` | As now | Unchanged, restyled |
| anything else | No | "Page not found" |

The server health check is removed from the home page.

## Behaviour

- **Navigation:** Home and Collections for everyone; Write, your profile and
  Account for members; Log in and Register for visitors; Log out for members.
- **Home tabs:** "All" lists every poem, newest first. "Following" lists the
  feed; a visitor is asked to log in.
- **Search:** finds text in titles and bodies on "All".
- **Paging:** long lists show 20 items with Previous and Next. The page number,
  tab and search text are kept in the address, so Back and refresh keep them.
- **Poems in lists:** title, author, the full text and reaction counts. Titles
  link to the poem and authors to their profile.
- **Reactions:** pressing Like or Dislike sets or switches it; pressing the
  chosen one again clears it. A visitor is sent to log in.
- **Follow:** shown on other users' profiles only.
- **Owner actions:** Edit and Delete appear only to the owner. Delete asks for
  confirmation. Opening someone else's edit page says it is not yours.
- **Add to collection:** on a poem page, a member picks one of their
  collections, or is offered to create one first. Adding a poem twice is not an
  error.
- **Remove from collection:** the owner can remove a poem on the collection page.
- **Expired log in:** a `401` signs the user out, and pages that need an account
  send them to log in.

## States

Every view that uses the API has:

- a loading state
- an error message with "Try again"
- an empty state that says what to do next
- "not found" for a missing poem, user or collection

Buttons that send data are disabled while sending and show any error. Forms
apply the API's input rules (phase 4 requirements) and keep what was typed when
saving fails.

## Look

- A sage green palette and a monospace font throughout, in plain CSS.
- A system monospace font stack, so nothing is downloaded.
- Text and buttons have at least 4.5:1 contrast.
- Poems are plain text, with line breaks and indentation kept and long lines
  wrapped.
- Base styles target a 360px wide phone; media queries scale up. Touch targets
  are at least 44px.

## Out of scope

Dark mode, lists of followers and followed users, editing a profile, reordering
poems in a collection, and new backend endpoints.

## Decisions

- **No new dependencies** and no database or API changes.
- **No frontend test framework.** The phase adds no backend logic; it is checked
  by lint, build and the manual checklist.
- **Zustand holds shared state**, such as the signed-in user. A page's own data
  stays in that page.
