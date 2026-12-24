from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import func, select

from app.models import Follow, Poem, Reaction
from tests.factories import make_user, signed_in

START = datetime(2026, 1, 1, tzinfo=UTC)


@pytest.fixture
def people(db):
    """amal follows badr; badr and celine follow amal."""
    amal, badr, celine = make_user("amal"), make_user("Badr"), make_user("celine")
    amal.following = [badr]
    badr.following = [amal]
    celine.following = [amal]
    db.add_all([amal, badr, celine])
    db.commit()
    return {"amal": amal, "badr": badr, "celine": celine}


def add_poem(db, author, title, day):
    poem = Poem(author=author, title=title, body="A line.", created_at=START + timedelta(days=day))
    db.add(poem)
    db.commit()
    return poem


def follows(db):
    return db.scalar(select(func.count()).select_from(Follow))


def test_profile_has_the_counts_and_no_private_fields(api, db, people):
    add_poem(db, people["amal"], "Kettle", 1)
    add_poem(db, people["amal"], "Low Tide", 2)

    body = api.get("/api/users/AMAL").json()

    assert set(body) == {
        "username", "created_at", "poem_count", "follower_count",
        "following_count", "is_following",
    }  # fmt: skip
    assert body["username"] == "amal"
    assert (body["poem_count"], body["follower_count"], body["following_count"]) == (2, 2, 1)
    assert body["is_following"] is False


@pytest.mark.parametrize(
    "viewer, username, expected",
    [
        ("amal", "badr", True),
        ("celine", "badr", False),
        ("amal", "celine", False),
        ("amal", "amal", False),
    ],
)
def test_is_following_is_about_the_viewer(api, people, viewer, username, expected):
    response = api.get(f"/api/users/{username}", headers=signed_in(people[viewer]))

    assert response.json()["is_following"] is expected


def test_follow_and_unfollow(api, db, people):
    url = "/api/users/BADR/follow"
    headers = signed_in(people["celine"])

    for _ in range(2):
        response = api.put(url, headers=headers)
        assert response.status_code == 200
        body = response.json()
        assert (body["username"], body["follower_count"], body["is_following"]) == ("Badr", 2, True)
    assert follows(db) == 4

    for _ in range(2):
        response = api.delete(url, headers=headers)
        assert response.status_code == 204
        assert response.content == b""
    assert follows(db) == 3


def test_following_yourself_is_rejected(api, db, people):
    response = api.put("/api/users/Amal/follow", headers=signed_in(people["amal"]))

    assert response.status_code == 422
    assert follows(db) == 3


@pytest.mark.parametrize("username", ["nobody", "a%00", "%25"])
@pytest.mark.parametrize("method, path", [("get", ""), ("put", "/follow"), ("delete", "/follow")])
def test_an_unknown_user_is_404(api, people, method, path, username):
    response = api.request(
        method, f"/api/users/{username}{path}", headers=signed_in(people["amal"])
    )

    assert response.status_code == 404


def test_feed_holds_only_followed_users_poems_newest_first(api, db, people):
    add_poem(db, people["amal"], "Mine", 4)
    older = add_poem(db, people["badr"], "Older", 1)
    add_poem(db, people["badr"], "Newer", 3)
    add_poem(db, people["celine"], "Unfollowed", 2)
    db.add(Reaction(user=people["amal"], poem=older, is_like=True))
    db.commit()
    headers = signed_in(people["amal"])

    body = api.get("/api/feed", headers=headers).json()

    assert [poem["title"] for poem in body["items"]] == ["Newer", "Older"]
    assert body["total"] == 2
    assert [poem["my_reaction"] for poem in body["items"]] == [None, "like"]
    second = api.get("/api/feed?limit=1&offset=1", headers=headers).json()
    assert [poem["title"] for poem in second["items"]] == ["Older"]
    assert second["total"] == 2


def test_feed_is_empty_when_following_no_one(api, db):
    dana = make_user("dana")
    db.add(dana)
    db.commit()

    assert api.get("/api/feed", headers=signed_in(dana)).json() == {"items": [], "total": 0}


@pytest.mark.parametrize(
    "method, path",
    [("put", "/api/users/amal/follow"), ("delete", "/api/users/amal/follow"), ("get", "/api/feed")],
)
def test_these_need_a_token(api, people, method, path):
    assert api.request(method, path).status_code == 401


def test_profile_rejects_a_bad_token(api, people):
    response = api.get("/api/users/amal", headers={"Authorization": "Bearer nope"})

    assert response.status_code == 401
