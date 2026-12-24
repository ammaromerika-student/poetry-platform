from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import func, select

from app.models import Collection, CollectionPoem, Poem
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
    user = make_user("Badr")
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def collection(db, amal):
    collection = Collection(
        owner=amal,
        name="Shore",
        description="By the sea.",
        poems=[Poem(author=amal, title="Low Tide", body="The sea.")],
        created_at=START,
    )
    db.add(collection)
    db.commit()
    return collection


def count(db, model):
    return db.scalar(select(func.count()).select_from(model))


def test_create_returns_the_new_collection(api, amal):
    data = {"name": "  Night  ", "description": "After dark."}

    response = api.post("/api/collections", json=data, headers=signed_in(amal))

    assert response.status_code == 201
    body = response.json()
    assert set(body) == {"id", "name", "description", "owner", "created_at", "poem_count"}
    assert (body["name"], body["description"]) == ("Night", "After dark.")
    assert body["owner"] == {"username": "amal"}
    assert body["poem_count"] == 0
    assert api.get(f"/api/collections/{body['id']}").json() == body


@pytest.mark.parametrize("extra", [{}, {"description": None}, {"description": "  "}])
def test_the_description_is_optional(api, amal, extra):
    response = api.post(
        "/api/collections", json={"name": "Night", **extra}, headers=signed_in(amal)
    )

    assert response.status_code == 201
    assert response.json()["description"] is None


def test_names_may_repeat_and_fields_may_be_at_their_limits(api, amal):
    data = {"name": "n" * 100, "description": "d" * 500}

    for _ in range(2):
        response = api.post("/api/collections", json=data, headers=signed_in(amal))
        assert response.status_code == 201


INVALID_FIELDS = [
    ("name", ""),
    ("name", "   "),
    ("name", "n" * 101),
    ("name", "a\x00"),
    ("name", None),
    ("description", "d" * 501),
    ("description", "a\x00"),
    ("description", 7),
]


@pytest.mark.parametrize("field, value", INVALID_FIELDS)
def test_create_rejects_invalid_input(api, db, amal, field, value):
    data = {"name": "Night", field: value}

    response = api.post("/api/collections", json=data, headers=signed_in(amal))

    assert response.status_code == 422
    assert count(db, Collection) == 0


@pytest.mark.parametrize("field, value", INVALID_FIELDS)
def test_update_rejects_invalid_input(api, db, amal, collection, field, value):
    response = api.patch(
        f"/api/collections/{collection.id}", json={field: value}, headers=signed_in(amal)
    )

    assert response.status_code == 422
    db.refresh(collection)
    assert (collection.name, collection.description) == ("Shore", "By the sea.")


@pytest.mark.parametrize(
    "changes, expected",
    [
        ({"name": "Coast"}, ("Coast", "By the sea.")),
        ({"description": "New."}, ("Shore", "New.")),
        ({"description": None}, ("Shore", None)),
        ({"description": ""}, ("Shore", None)),
        ({}, ("Shore", "By the sea.")),
    ],
)
def test_update_changes_only_the_fields_sent(api, amal, collection, changes, expected):
    response = api.patch(
        f"/api/collections/{collection.id}", json=changes, headers=signed_in(amal)
    )

    assert response.status_code == 200
    body = response.json()
    assert (body["name"], body["description"]) == expected
    assert body["poem_count"] == 1


def test_list_is_newest_first_paginated_and_filtered_by_owner(api, db, amal, badr, collection):
    db.add_all(
        [
            Collection(owner=badr, name="Maps", created_at=START + timedelta(days=2)),
            Collection(owner=amal, name="Night", created_at=START + timedelta(days=1)),
        ]
    )
    db.commit()

    def listed(query=""):
        body = api.get(f"/api/collections{query}").json()
        return [(item["name"], item["poem_count"]) for item in body["items"]], body["total"]

    assert listed() == ([("Maps", 0), ("Night", 0), ("Shore", 1)], 3)
    assert listed("?limit=1&offset=1") == ([("Night", 0)], 3)
    assert listed("?owner=AMAL") == ([("Night", 0), ("Shore", 1)], 2)
    assert listed("?owner=badr") == ([("Maps", 0)], 1)
    assert listed("?owner=nobody") == ([], 0)


@pytest.mark.parametrize("query", ["limit=0", "limit=101", "offset=-1", "owner=a%00"])
def test_list_rejects_invalid_parameters(api, query):
    assert api.get(f"/api/collections?{query}").status_code == 422


def test_delete_keeps_the_poems(api, db, amal, collection):
    url = f"/api/collections/{collection.id}"

    response = api.delete(url, headers=signed_in(amal))

    assert response.status_code == 204
    assert response.content == b""
    assert api.get(url).status_code == 404
    assert (count(db, Collection), count(db, CollectionPoem), count(db, Poem)) == (0, 0, 1)


@pytest.mark.parametrize("method", ["patch", "delete"])
def test_only_the_owner_can_change_a_collection(api, db, badr, collection, method):
    kwargs = {"json": {"name": "Mine now"}} if method == "patch" else {}

    response = api.request(
        method, f"/api/collections/{collection.id}", headers=signed_in(badr), **kwargs
    )

    assert response.status_code == 403
    db.refresh(collection)
    assert collection.name == "Shore"


@pytest.mark.parametrize("method", ["get", "patch", "delete"])
def test_a_missing_collection_is_404(api, amal, method):
    kwargs = {"json": {"name": "New"}} if method == "patch" else {}

    response = api.request(method, "/api/collections/999999", headers=signed_in(amal), **kwargs)

    assert response.status_code == 404


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer not-a-token"}])
@pytest.mark.parametrize("method, path", [("post", ""), ("patch", "/{id}"), ("delete", "/{id}")])
def test_writing_needs_a_valid_token(api, db, collection, method, path, headers):
    kwargs = {} if method == "delete" else {"json": {"name": "New"}}

    response = api.request(
        method, "/api/collections" + path.format(id=collection.id), headers=headers, **kwargs
    )

    assert response.status_code == 401
    assert count(db, Collection) == 1
