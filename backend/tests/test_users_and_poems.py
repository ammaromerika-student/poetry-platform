import pytest
from sqlalchemy.exc import IntegrityError

from app.models import Poem, User


def make_user(username="amal", email="amal@example.com"):
    return User(username=username, email=email, password_hash="not-a-real-hash")


@pytest.mark.parametrize(
    ("username", "email", "constraint"),
    [
        ("amal", "other@example.com", "uq_users_username_lower"),
        ("AMAL", "other@example.com", "uq_users_username_lower"),
        ("other", "amal@example.com", "uq_users_email_lower"),
        ("other", "Amal@Example.COM", "uq_users_email_lower"),
    ],
)
def test_usernames_and_emails_are_unique_ignoring_case(db, username, email, constraint):
    db.add(make_user())
    db.commit()

    db.add(make_user(username, email))

    with pytest.raises(IntegrityError, match=constraint):
        db.commit()


def test_a_user_has_many_poems(db):
    user = make_user()
    user.poems = [Poem(title="One", body="First"), Poem(title="Two", body="Second")]
    db.add(user)
    db.commit()

    assert {poem.title for poem in user.poems} == {"One", "Two"}
    assert all(poem.author is user for poem in user.poems)
    assert user.created_at.tzinfo is not None
    assert user.poems[0].updated_at.tzinfo is not None


def test_a_poem_needs_an_existing_author(db):
    db.add(Poem(author_id=999_999, title="Orphan", body="No one wrote me"))

    with pytest.raises(IntegrityError, match="fk_poems_author_id_users"):
        db.commit()
