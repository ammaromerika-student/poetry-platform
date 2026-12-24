from sqlalchemy import func, select

from app.models import Collection, CollectionPoem, Follow, Poem, Reaction, User
from app.security import password_hash
from app.seed import SAMPLE_PASSWORD, seed
from tests.factories import make_user

MODELS = (User, Poem, Reaction, Follow, Collection, CollectionPoem)


def row_counts(db):
    return {
        model.__tablename__: db.scalar(select(func.count()).select_from(model))
        for model in MODELS
    }


def test_fills_an_empty_database(db):
    assert seed(db) is True

    assert all(count > 0 for count in row_counts(db).values())


def test_running_again_changes_nothing(db):
    seed(db)
    before = row_counts(db)

    assert seed(db) is False
    assert row_counts(db) == before


def test_leaves_a_database_with_users_alone(db):
    db.add(make_user("someone"))
    db.commit()

    assert seed(db) is False
    assert row_counts(db)["users"] == 1
    assert row_counts(db)["poems"] == 0


def test_passwords_are_stored_only_as_hashes(db):
    seed(db)

    for user in db.scalars(select(User)):
        assert user.password_hash != SAMPLE_PASSWORD
        assert password_hash.verify(SAMPLE_PASSWORD, user.password_hash)
