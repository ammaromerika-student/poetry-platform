from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import func, select

from app.models import Collection, CollectionPoem, Poem, Reaction
from tests.factories import make_user, signed_in

START = datetime(2026, 1, 1, tzinfo=UTC)


@pytest.fixture
def amal(db):
    user = make_user("amal")
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def badr(db):
    user = make_user("badr")
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def poems(db, badr):
    """Three poems by badr, so amal collects someone else's work."""
    poems = [Poem(author=badr, title=title, body="A line.") for title in ("One", "Two", "Three")]
    db.add_all(poems)
    db.commit()
    return poems


@pytest.fixture
def collection(db, amal):
    collection = Collection(owner=amal, name="Shore")
    db.add(collection)
    db.commit()
    return collection


def links(db):
    return db.scalar(select(func.count()).select_from(CollectionPoem))


def place(db, collection, poem, minute):
    db.add(
        CollectionPoem(
            collection_id=collection.id,
            poem_id=poem.id,
            created_at=START + timedelta(minutes=minute),
        )
    )
    db.commit()


def test_any_poem_is_added_once_and_can_be_removed(api, db, amal, collection, poems):
    url = f"/api/collections/{collection.id}/poems/{poems[0].id}"
    headers = signed_in(amal)

    for _ in range(2):
        response = api.put(url, headers=headers)
        assert response.status_code == 200
        assert response.json()["poem_count"] == 1
    assert links(db) == 1

    for _ in range(2):
        response = api.delete(url, headers=headers)
        assert response.status_code == 204
        assert response.content == b""
    assert links(db) == 0
    assert api.get(f"/api/poems/{poems[0].id}").status_code == 200


def test_poems_are_listed_in_the_order_added(api, db, amal, collection, poems):
    one, two, three = poems
    place(db, collection, three, 1)
    place(db, collection, one, 2)
    other = Collection(owner=amal, name="Other", poems=[two])
    db.add_all([other, Reaction(user=amal, poem=one, is_like=True)])
    db.commit()
    url = f"/api/collections/{collection.id}/poems"

    body = api.get(url).json()

    assert [poem["title"] for poem in body["items"]] == ["Three", "One"]
    assert body["total"] == 2
    assert [poem["my_reaction"] for poem in body["items"]] == [None, None]
    mine = api.get(url, headers=signed_in(amal)).json()["items"]
    assert [(poem["my_reaction"], poem["like_count"]) for poem in mine] == [(None, 0), ("like", 1)]
    second = api.get(f"{url}?limit=1&offset=1").json()
    assert [poem["title"] for poem in second["items"]] == ["One"]
    assert second["total"] == 2


def test_an_empty_collection_has_an_empty_page(api, collection, poems):
    response = api.get(f"/api/collections/{collection.id}/poems")

    assert response.json() == {"items": [], "total": 0}


@pytest.mark.parametrize("method", ["put", "delete"])
def test_only_the_owner_can_change_its_poems(api, db, badr, collection, poems, method):
    place(db, collection, poems[0], 1)
    poem = poems[1] if method == "put" else poems[0]

    response = api.request(
        method, f"/api/collections/{collection.id}/poems/{poem.id}", headers=signed_in(badr)
    )

    assert response.status_code == 403
    assert links(db) == 1


@pytest.mark.parametrize("method", ["put", "delete"])
@pytest.mark.parametrize("missing", ["collection", "poem"])
def test_a_missing_collection_or_poem_is_404(api, amal, collection, poems, method, missing):
    collection_id = 999999 if missing == "collection" else collection.id
    poem_id = 999999 if missing == "poem" else poems[0].id

    response = api.request(
        method, f"/api/collections/{collection_id}/poems/{poem_id}", headers=signed_in(amal)
    )

    assert response.status_code == 404


def test_listing_a_missing_collection_is_404(api):
    assert api.get("/api/collections/999999/poems").status_code == 404


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer not-a-token"}])
@pytest.mark.parametrize("method", ["put", "delete"])
def test_changing_poems_needs_a_valid_token(api, collection, poems, method, headers):
    url = f"/api/collections/{collection.id}/poems/{poems[0].id}"

    assert api.request(method, url, headers=headers).status_code == 401


def test_listing_rejects_a_bad_token_and_bad_pagination(api, collection):
    url = f"/api/collections/{collection.id}/poems"

    assert api.get(url, headers={"Authorization": "Bearer nope"}).status_code == 401
    assert api.get(f"{url}?limit=0").status_code == 422
