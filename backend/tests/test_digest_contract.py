"""What the daily digest workflow (automation/daily-digest.json) needs from the API."""

from datetime import UTC, datetime

from app.models import Poem, Reaction
from tests.factories import make_user


def test_a_visitor_gets_100_poems_with_everything_the_digest_shows(api, db):
    author, reader = make_user("amal"), make_user("badr")
    created = datetime(2026, 1, 1, 12, tzinfo=UTC)
    poem = Poem(author=author, title="Kettle", body="  Indented,\n\nand broken.", created_at=created)
    db.add_all([poem, Reaction(user=reader, poem=poem, is_like=True)])
    db.commit()

    response = api.get("/api/poems?limit=100")

    assert response.status_code == 200
    assert response.json()["total"] == 1
    [item] = response.json()["items"]
    assert item["id"] == poem.id
    assert item["title"] == "Kettle"
    assert item["body"] == "  Indented,\n\nand broken."
    assert item["author"] == {"username": "amal"}
    assert (item["like_count"], item["dislike_count"]) == (1, 0)
    # The workflow compares this with the current time, so it must name its time zone.
    assert datetime.fromisoformat(item["created_at"]).utcoffset() is not None
