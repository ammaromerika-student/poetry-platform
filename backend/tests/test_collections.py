import pytest
from sqlalchemy import insert
from sqlalchemy.exc import IntegrityError

from app.models import Collection, CollectionPoem, Poem
from tests.factories import make_user


@pytest.fixture
def users(db):
    amal, badr = make_user("amal"), make_user("badr")
    db.add_all([amal, badr])
    db.commit()
    return amal, badr


def test_a_user_has_many_collections(db, users):
    amal, _ = users
    amal.collections = [Collection(name="Sea"), Collection(name="Night", description="Late")]
    db.commit()

    assert {c.name for c in amal.collections} == {"Sea", "Night"}
    assert all(c.owner is amal for c in amal.collections)


def test_collections_and_poems_are_many_to_many(db, users):
    amal, badr = users
    one = Poem(author=amal, title="One", body="First")
    two = Poem(author=badr, title="Two", body="Second")
    # A collection may hold other users' poems.
    sea = Collection(owner=amal, name="Sea", poems=[one, two])
    night = Collection(owner=badr, name="Night", poems=[one])
    db.add_all([sea, night])
    db.commit()

    assert {poem.title for poem in sea.poems} == {"One", "Two"}
    assert {c.name for c in one.collections} == {"Sea", "Night"}


def test_a_poem_appears_once_in_a_collection(db, users):
    amal, _ = users
    poem = Poem(author=amal, title="One", body="First")
    sea = Collection(owner=amal, name="Sea", poems=[poem])
    db.add(sea)
    db.commit()

    statement = insert(CollectionPoem).values(collection_id=sea.id, poem_id=poem.id)

    with pytest.raises(IntegrityError, match="pk_collection_poems"):
        db.execute(statement)
