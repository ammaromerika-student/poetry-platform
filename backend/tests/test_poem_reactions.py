from datetime import UTC, datetime

import pytest
from sqlalchemy import func, select

from app.models import Poem, Reaction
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
def badr(db):
    user = make_user("badr")
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def poem(db, amal):
    poem = Poem(author=amal, title="Low Tide", body="The sea.", updated_at=LONG_AGO)
    db.add(poem)
    db.commit()
    return poem


def summary(response):
    assert response.status_code == 200
    body = response.json()
    return body["like_count"], body["dislike_count"], body["my_reaction"]


def test_a_reaction_can_be_set_switched_and_cleared(api, db, badr, poem):
    url = f"/api/poems/{poem.id}/reaction"
    headers = signed_in(badr)

    def react(reaction):
        return summary(api.put(url, json={"reaction": reaction}, headers=headers))

    assert react("like") == (1, 0, "like")
    assert react("like") == (1, 0, "like")
    assert react("dislike") == (0, 1, "dislike")
    for _ in range(2):
        response = api.delete(url, headers=headers)
        assert response.status_code == 204
        assert response.content == b""
    assert summary(api.get(f"/api/poems/{poem.id}", headers=headers)) == (0, 0, None)
    assert db.scalar(select(func.count()).select_from(Reaction)) == 0
    db.refresh(poem)
    assert poem.updated_at == LONG_AGO


def test_users_only_change_their_own_reaction(api, amal, badr, poem):
    url = f"/api/poems/{poem.id}/reaction"
    # Authors may react to their own poems.
    api.put(url, json={"reaction": "like"}, headers=signed_in(amal))

    response = api.put(url, json={"reaction": "dislike"}, headers=signed_in(badr))

    assert summary(response) == (1, 1, "dislike")
    api.delete(url, headers=signed_in(badr))
    assert summary(api.get(f"/api/poems/{poem.id}", headers=signed_in(amal))) == (1, 0, "like")


@pytest.mark.parametrize(
    "data", [{}, {"reaction": None}, {"reaction": "love"}, {"reaction": "Like"}, {"reaction": True}]
)
def test_an_invalid_reaction_is_rejected(api, badr, poem, data):
    url = f"/api/poems/{poem.id}/reaction"

    assert api.put(url, json=data, headers=signed_in(badr)).status_code == 422


@pytest.mark.parametrize("method", ["put", "delete"])
def test_reacting_to_a_missing_poem_is_404(api, badr, method):
    kwargs = {"json": {"reaction": "like"}} if method == "put" else {}

    response = api.request(
        method, "/api/poems/999999/reaction", headers=signed_in(badr), **kwargs
    )

    assert response.status_code == 404


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer not-a-token"}])
@pytest.mark.parametrize("method", ["put", "delete"])
def test_reacting_needs_a_valid_token(api, poem, method, headers):
    kwargs = {"json": {"reaction": "like"}} if method == "put" else {}

    response = api.request(method, f"/api/poems/{poem.id}/reaction", headers=headers, **kwargs)

    assert response.status_code == 401
