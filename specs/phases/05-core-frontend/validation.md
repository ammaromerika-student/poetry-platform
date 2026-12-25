# Phase 5: Validation checklist

The pull request is ready when every item is checked.

## Visitor

- [x] Can browse, page through and search poems, and read one
- [x] Can view profiles and collections
- [x] Is sent to log in by the "Following" tab, reacting, following and every
      page that needs an account, and returns afterwards

## Member

- [x] Can create, edit and delete a poem
- [x] Can like, dislike, switch and clear
- [x] Can follow and unfollow, and the "Following" tab updates
- [x] Can create, edit and delete a collection
- [x] Can add a poem to a collection and remove it
- [x] Sees no edit or delete controls on other people's content

## States and layout

- [x] Every view shows loading, empty and error states, including when the
      server is down
- [x] Missing poems, users, collections and addresses show "not found"
- [x] Back and refresh keep the tab, search and page
- [x] An expired or altered token signs the user out
- [x] Every page works at 360px and at desktop width
- [x] Poems keep their line breaks and are never rendered as HTML
- [x] Text and buttons meet 4.5:1 contrast

## Tests and setup

- [x] `pytest` passes
- [x] `npm run lint` and `npm run build` pass
- [x] All API calls are in `services/api.js`
- [x] Phase 5 is ticked off in the roadmap
