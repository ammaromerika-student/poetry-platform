"""The delete table in the phase 2 requirements.

Rows are deleted with plain SQL, so it is the database that does the cascading.
"""

import pytest
from sqlalchemy import delete, select

from app.models import Collection, CollectionPoem, Follow, Poem, Reaction, User
from tests.factories import make_user


@pytest.fixture
def data(db):
    """Two users who each own a poem and a collection, and use the other's."""
    amal, badr = make_user("amal"), make_user("badr")
    tide = Poem(author=amal, title="Tide", body="One")
    stair = Poem(author=badr, title="Stair", body="Two")
    amals = Collection(owner=amal, name="Amal's", poems=[tide, stair])
    badrs = Collection(owner=badr, name="Badr's", poems=[tide, stair])
    amal.following = [badr]
    badr.following = [amal]
    db.add_all(
        [
            amals,
            badrs,
            Reaction(user=amal, poem=tide, is_like=True),
            Reaction(user=amal, poem=stair, is_like=True),
            Reaction(user=badr, poem=tide, is_like=False),
            Reaction(user=badr, poem=stair, is_like=True),
        ]
    )
    db.commit()
    # Plain numbers, which stay readable after the rows are gone.
    return {
        "amal": amal.id,
        "badr": badr.id,
        "tide": tide.id,
        "stair": stair.id,
        "amals": amals.id,
        "badrs": badrs.id,
    }


def rows(db, *columns):
    return {tuple(row) for row in db.execute(select(*columns))}


def remaining(db):
    return {
        "users": rows(db, User.id),
        "poems": rows(db, Poem.id),
        "collections": rows(db, Collection.id),
        "reactions": rows(db, Reaction.user_id, Reaction.poem_id),
        "follows": rows(db, Follow.follower_id, Follow.followed_id),
        "collection_poems": rows(db, CollectionPoem.collection_id, CollectionPoem.poem_id),
    }


def test_deleting_a_poem_removes_its_reactions_and_places_in_collections(db, data):
    before = remaining(db)
    tide = data["tide"]

    db.execute(delete(Poem).where(Poem.id == tide))

    assert remaining(db) == before | {
        "poems": {(data["stair"],)},
        "reactions": {(data["amal"], data["stair"]), (data["badr"], data["stair"])},
        "collection_poems": {
            (data["amals"], data["stair"]),
            (data["badrs"], data["stair"]),
        },
    }


def test_deleting_a_collection_keeps_its_poems(db, data):
    before = remaining(db)

    db.execute(delete(Collection).where(Collection.id == data["amals"]))

    assert remaining(db) == before | {
        "collections": {(data["badrs"],)},
        "collection_poems": {
            (data["badrs"], data["tide"]),
            (data["badrs"], data["stair"]),
        },
    }


def test_deleting_a_user_removes_only_what_is_theirs(db, data):
    db.execute(delete(User).where(User.id == data["amal"]))

    assert remaining(db) == {
        "users": {(data["badr"],)},
        "poems": {(data["stair"],)},
        "collections": {(data["badrs"],)},
        "reactions": {(data["badr"], data["stair"])},
        "follows": set(),
        "collection_poems": {(data["badrs"], data["stair"])},
    }


@pytest.mark.parametrize("name", ["amal", "tide", "amals"])
def test_deleting_through_the_models_leaves_it_to_the_database(db, data, name):
    model = {"amal": User, "tide": Poem, "amals": Collection}[name]

    db.delete(db.get(model, data[name]))
    db.commit()

    assert db.get(model, data[name]) is None
