# Mission

Poetry Platform is a place to publish poems, discover other people's, and
organise favourites into collections. Later, readers can also ask questions
about the poems, and AI assistants can use the platform as an MCP tool.

## Who it is for

- **Readers** browse poems, collections and profiles without an account.
- **Members** sign in to publish, follow, react and collect.
- **AI assistants** (later) reach the same features through MCP.

## What users can do

| Capability | Visitor | Member |
| --- | --- | --- |
| Read poems, collections and profiles | Yes | Yes |
| Ask questions about poems (phase 8) | Yes | Yes |
| Create poems; edit and delete their own | No | Yes |
| Like or dislike a poem | No | Yes |
| Follow and unfollow other users | No | Yes |
| Create collections; edit and delete their own | No | Yes |

## Product rules

- Everything published is public. There are no drafts or private poems.
- Only the owner can edit or delete a poem or collection.
- A member has at most one reaction per poem: like, dislike or none.
- A member cannot follow themselves, or follow the same user twice.
- A collection can hold any poem on the platform, not only its owner's. A poem
  appears at most once in a collection, and can be in many collections.
- Deleting a poem removes it from collections and deletes its reactions.
  Deleting a collection never deletes its poems.

## Later capabilities

- **Daily digest:** an automated workflow collects the last day's new poems into
  a file for whoever runs the platform. Nothing is sent to users.
- **MCP server:** AI assistants can use the platform through tools.
- **RAG knowledge base:** poems are indexed so users can ask questions about
  them and get answers that cite the poems used.

## Principles

- **Simple first.** Build what the current phase needs and nothing more.
- **Clean and functional UI.** The poem is the focus. Design for phones first.
- **Clear feedback.** Every screen that loads data handles loading, empty and
  error states.

## Out of scope

Comments, direct messages, notifications, image uploads, admin or moderation
tools, social login, and native mobile apps.
