import pytest
from sqlalchemy import insert
from sqlalchemy.exc import IntegrityError

from app.models import Follow, Poem, Reaction
from tests.factories import make_user


@pytest.fixture
def users(db):
    amal, badr = make_user("amal"), make_user("badr")
    db.add_all([amal, badr])
    db.commit()
    return amal, badr


@pytest.mark.parametrize("second_is_like", [True, False])
def test_one_reaction_per_user_and_poem(db, users, second_is_like):
    amal, badr = users
    poem = Poem(author=amal, title="One", body="First")
    db.add(Reaction(user=badr, poem=poem, is_like=True))
    db.commit()

    # A plain insert, so the database is what rejects it.
    statement = insert(Reaction).values(
        user_id=badr.id, poem_id=poem.id, is_like=second_is_like
    )

    with pytest.raises(IntegrityError, match="pk_reactions"):
        db.execute(statement)


def test_users_and_poems_are_linked_through_reactions(db, users):
    amal, badr = users
    poem = Poem(author=amal, title="One", body="First")
    db.add_all(
        [
            Reaction(user=amal, poem=poem, is_like=False),
            Reaction(user=badr, poem=poem, is_like=True),
        ]
    )
    db.commit()

    assert {reaction.user.username for reaction in poem.reactions} == {"amal", "badr"}
    assert [reaction.poem for reaction in badr.reactions] == [poem]


def test_follows_work_in_both_directions(db, users):
    amal, badr = users
    amal.following.append(badr)
    db.commit()

    assert amal.following == [badr]
    assert badr.followers == [amal]
    assert badr.following == []

    # Following back is a different pair, so it is allowed.
    badr.following.append(amal)
    db.commit()

    assert amal.followers == [badr]


def test_a_follow_cannot_be_repeated(db, users):
    amal, badr = users
    db.add(Follow(follower_id=amal.id, followed_id=badr.id))
    db.commit()

    statement = insert(Follow).values(follower_id=amal.id, followed_id=badr.id)

    with pytest.raises(IntegrityError, match="pk_follows"):
        db.execute(statement)


def test_a_user_cannot_follow_themselves(db, users):
    amal, _ = users
    db.add(Follow(follower_id=amal.id, followed_id=amal.id))

    with pytest.raises(IntegrityError, match="ck_follows_no_self_follow"):
        db.commit()
