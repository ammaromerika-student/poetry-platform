from datetime import UTC, datetime, timedelta

import pytest

from app.models import Poem, Reaction
from app.security import create_access_token
from tests.factories import make_user

START = datetime(2026, 1, 1, tzinfo=UTC)


def make_poem(author, title="Low Tide", body="The sea steps back.", day=0):
    return Poem(author=author, title=title, body=body, created_at=START + timedelta(days=day))


def signed_in(user):
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


def titles(response):
    assert response.status_code == 200
    return [poem["title"] for poem in response.json()["items"]]


@pytest.fixture
def poems(db):
    amal, badr = make_user("amal"), make_user("Badr")
    db.add_all(
        [
            make_poem(amal, "Kettle", "It says nothing.", day=1),
            make_poem(badr, "Folded Map", "A crease, 100% mine.", day=3),
            make_poem(amal, "Low_Tide", "The SEA steps back.", day=2),
        ]
    )
    db.commit()


def test_list_is_newest_first_with_a_total(api, poems):
    response = api.get("/api/poems")

    assert titles(response) == ["Folded Map", "Low_Tide", "Kettle"]
    assert response.json()["total"] == 3


@pytest.mark.parametrize(
    "query, expected",
    [
        ("limit=2", ["Folded Map", "Low_Tide"]),
        ("limit=2&offset=2", ["Kettle"]),
        ("offset=3", []),
    ],
)
def test_list_is_paginated(api, poems, query, expected):
    response = api.get(f"/api/poems?{query}")

    assert titles(response) == expected
    assert response.json()["total"] == 3


def test_list_returns_20_poems_by_default(api, db):
    author = make_user()
    db.add_all([make_poem(author, str(number)) for number in range(21)])
    db.commit()

    body = api.get("/api/poems").json()

    assert len(body["items"]) == 20
    assert body["total"] == 21


@pytest.mark.parametrize(
    "params, expected",
    [
        ({"author": "AMAL"}, ["Low_Tide", "Kettle"]),
        ({"author": "badr"}, ["Folded Map"]),
        ({"author": "nobody"}, []),
        ({"q": "sea"}, ["Low_Tide"]),
        ({"q": "kettle"}, ["Kettle"]),
        ({"q": "%"}, ["Folded Map"]),
        ({"q": "_"}, ["Low_Tide"]),
        ({"q": "s", "author": "amal"}, ["Low_Tide", "Kettle"]),
        ({"q": "crease", "author": "amal"}, []),
    ],
)
def test_list_filters(api, poems, params, expected):
    response = api.get("/api/poems", params=params)

    assert titles(response) == expected
    assert response.json()["total"] == len(expected)


@pytest.mark.parametrize(
    "params",
    [
        {"limit": 0},
        {"limit": 101},
        {"offset": -1},
        {"offset": 10**20},
        {"q": "a" * 101},
        {"q": "a\x00"},
        {"author": "a\x00"},
    ],
)
def test_list_rejects_invalid_parameters(api, params):
    assert api.get("/api/poems", params=params).status_code == 422


def test_detail_has_counts_and_only_the_viewers_reaction(api, db):
    amal, badr, celine = make_user("amal"), make_user("badr"), make_user("celine")
    dana = make_user("dana")
    poem = make_poem(amal, body="  Indented,\nand broken.")
    other = make_poem(amal, "Kettle")
    db.add_all(
        [
            poem,
            dana,
            Reaction(user=amal, poem=poem, is_like=True),
            Reaction(user=badr, poem=poem, is_like=True),
            Reaction(user=celine, poem=poem, is_like=False),
            Reaction(user=dana, poem=other, is_like=True),
        ]
    )
    db.commit()
    url = f"/api/poems/{poem.id}"

    body = api.get(url).json()

    assert set(body) == {
        "id", "title", "body", "author", "created_at", "updated_at",
        "like_count", "dislike_count", "my_reaction",
    }  # fmt: skip
    assert body["body"] == "  Indented,\nand broken."
    assert body["author"] == {"username": "amal"}
    assert (body["like_count"], body["dislike_count"]) == (2, 1)
    assert body["my_reaction"] is None
    for user, reaction in [(amal, "like"), (celine, "dislike"), (dana, None)]:
        assert api.get(url, headers=signed_in(user)).json()["my_reaction"] == reaction
    listed = api.get("/api/poems", headers=signed_in(celine)).json()["items"]
    assert {item["title"]: item["my_reaction"] for item in listed} == {
        "Low Tide": "dislike",
        "Kettle": None,
    }


@pytest.mark.parametrize("poem_id", [0, 999999, 2**31 - 1])
def test_detail_of_a_missing_poem_is_404(api, poem_id):
    assert api.get(f"/api/poems/{poem_id}").status_code == 404


def test_detail_rejects_an_id_too_large_for_the_database(api):
    assert api.get(f"/api/poems/{10**20}").status_code == 422


@pytest.mark.parametrize("path", ["/api/poems", "/api/poems/1"])
@pytest.mark.parametrize("authorization", ["", "Bearer not-a-token", "Basic ZGFuYTpwYXNz"])
def test_reading_rejects_a_bad_token(api, path, authorization):
    response = api.get(path, headers={"Authorization": authorization})

    assert response.status_code == 401
