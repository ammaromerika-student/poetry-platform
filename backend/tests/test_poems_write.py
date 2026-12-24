from datetime import UTC, datetime

import pytest
from sqlalchemy import func, select

from app.models import Collection, Poem, Reaction
from app.security import create_access_token
from tests.factories import make_user

LONG_AGO = datetime(2026, 1, 1, tzinfo=UTC)


def signed_in(user):
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.fixture
def amal(db):
    user = make_user("amal")
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def poem(db, amal):
    poem = Poem(
        author=amal,
        title="Low Tide",
        body="The sea steps back.",
        created_at=LONG_AGO,
        updated_at=LONG_AGO,
    )
    db.add(poem)
    db.commit()
    return poem


def count(db, model):
    return db.scalar(select(func.count()).select_from(model))


def test_create_returns_the_new_poem(api, amal):
    data = {"title": "  Kettle  ", "body": "  All morning\n    it says nothing.\n"}

    response = api.post("/api/poems", json=data, headers=signed_in(amal))

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Kettle"
    assert body["body"] == data["body"]
    assert body["author"] == {"username": "amal"}
    assert (body["like_count"], body["dislike_count"], body["my_reaction"]) == (0, 0, None)
    assert api.get(f"/api/poems/{body['id']}").json() == body


def test_the_author_is_the_signed_in_user_whatever_is_sent(api, db, amal):
    badr = make_user("badr")
    db.add(badr)
    db.commit()
    data = {"title": "Kettle", "body": "Steam.", "author_id": badr.id, "author": "badr"}

    response = api.post("/api/poems", json=data, headers=signed_in(amal))

    assert response.json()["author"] == {"username": "amal"}


def test_title_and_body_may_be_at_their_limits(api, amal):
    data = {"title": "t" * 200, "body": "b" * 1000}

    assert api.post("/api/poems", json=data, headers=signed_in(amal)).status_code == 201


INVALID_FIELDS = [
    ("title", ""),
    ("title", "   "),
    ("title", "t" * 201),
    ("title", "a\x00"),
    ("title", None),
    ("title", 7),
    ("body", ""),
    ("body", " \n\t "),
    ("body", "b" * 1001),
    ("body", "a\x00"),
    ("body", None),
]


@pytest.mark.parametrize("field, value", INVALID_FIELDS)
def test_create_rejects_invalid_input(api, db, amal, field, value):
    data = {"title": "Kettle", "body": "Steam.", field: value}

    response = api.post("/api/poems", json=data, headers=signed_in(amal))

    assert response.status_code == 422
    assert count(db, Poem) == 0


@pytest.mark.parametrize("data", [{}, {"title": "Kettle"}, {"body": "Steam."}])
def test_create_needs_a_title_and_a_body(api, amal, data):
    assert api.post("/api/poems", json=data, headers=signed_in(amal)).status_code == 422


@pytest.mark.parametrize(
    "changes",
    [{"title": "High Tide"}, {"body": "  It returns."}, {"title": "New", "body": "New."}, {}],
)
def test_update_changes_only_the_fields_sent(api, amal, poem, changes):
    response = api.patch(f"/api/poems/{poem.id}", json=changes, headers=signed_in(amal))

    assert response.status_code == 200
    body = response.json()
    expected = {"title": "Low Tide", "body": "The sea steps back.", **changes}
    assert {"title": body["title"], "body": body["body"]} == expected
    assert datetime.fromisoformat(body["created_at"]) == LONG_AGO
    assert (datetime.fromisoformat(body["updated_at"]) > LONG_AGO) == bool(changes)


@pytest.mark.parametrize("field, value", INVALID_FIELDS)
def test_update_rejects_invalid_input(api, db, amal, poem, field, value):
    response = api.patch(f"/api/poems/{poem.id}", json={field: value}, headers=signed_in(amal))

    assert response.status_code == 422
    db.refresh(poem)
    assert (poem.title, poem.body) == ("Low Tide", "The sea steps back.")


def test_delete_removes_the_poem_and_keeps_its_collections(api, db, amal, poem):
    db.add_all(
        [
            Reaction(user=amal, poem=poem, is_like=True),
            Collection(owner=amal, name="Shore", poems=[poem]),
        ]
    )
    db.commit()
    url = f"/api/poems/{poem.id}"

    response = api.delete(url, headers=signed_in(amal))

    assert response.status_code == 204
    assert response.content == b""
    assert api.get(url).status_code == 404
    assert (count(db, Poem), count(db, Reaction), count(db, Collection)) == (0, 0, 1)


@pytest.mark.parametrize("method", ["patch", "delete"])
def test_only_the_author_can_change_a_poem(api, db, poem, method):
    badr = make_user("badr")
    db.add(badr)
    db.commit()
    kwargs = {"json": {"title": "Mine now"}} if method == "patch" else {}

    response = api.request(method, f"/api/poems/{poem.id}", headers=signed_in(badr), **kwargs)

    assert response.status_code == 403
    db.refresh(poem)
    assert poem.title == "Low Tide"


@pytest.mark.parametrize("method", ["patch", "delete"])
def test_changing_a_missing_poem_is_404(api, amal, method):
    kwargs = {"json": {"title": "New"}} if method == "patch" else {}

    response = api.request(method, "/api/poems/999999", headers=signed_in(amal), **kwargs)

    assert response.status_code == 404


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer not-a-token"}])
@pytest.mark.parametrize("method, path", [("post", ""), ("patch", "/{id}"), ("delete", "/{id}")])
def test_writing_needs_a_valid_token(api, db, poem, method, path, headers):
    kwargs = {} if method == "delete" else {"json": {"title": "New", "body": "New."}}

    response = api.request(
        method, "/api/poems" + path.format(id=poem.id), headers=headers, **kwargs
    )

    assert response.status_code == 401
    assert count(db, Poem) == 1
