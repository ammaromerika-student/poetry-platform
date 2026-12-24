# Phase 5: Validation checklist

The pull request is ready when every item is checked.

## Visitor

- [ ] Can browse, page through and search poems, and read one
- [ ] Can view profiles and collections
- [ ] Is sent to log in by the "Following" tab, reacting, following and every
      page that needs an account, and returns afterwards

## Member

- [ ] Can create, edit and delete a poem
- [ ] Can like, dislike, switch and clear
- [ ] Can follow and unfollow, and the "Following" tab updates
- [ ] Can create, edit and delete a collection
- [ ] Can add a poem to a collection and remove it
- [ ] Sees no edit or delete controls on other people's content

## States and layout

- [ ] Every view shows loading, empty and error states, including when the
      server is down
- [ ] Missing poems, users, collections and addresses show "not found"
- [ ] Back and refresh keep the tab, search and page
- [ ] An expired or altered token signs the user out
- [ ] Every page works at 360px and at desktop width
- [ ] Poems keep their line breaks and are never rendered as HTML
- [ ] Text and buttons meet 4.5:1 contrast

## Tests and setup

- [ ] `pytest` passes
- [ ] `npm run lint` and `npm run build` pass
- [ ] All API calls are in `services/api.js`
- [ ] Phase 5 is ticked off in the roadmap
