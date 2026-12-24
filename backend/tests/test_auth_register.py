import pytest
from sqlalchemy import select

from app.database import get_db
from app.main import app
from app.models import User
from app.security import password_hash

VALID = {"username": "dana_1", "email": "Dana@Example.com", "password": "a-long-password"}


@pytest.fixture
def api(client, db):
    """The API, using the test database."""
    app.dependency_overrides[get_db] = lambda: db
    return client


def register(api, **changes):
    return api.post("/api/auth/register", json=VALID | changes)


def test_register_creates_the_user(api, db):
    response = register(api)

    assert response.status_code == 201
    body = response.json()
    assert set(body) == {"id", "username", "email", "created_at"}
    assert body["username"] == "dana_1"
    assert body["email"] == "dana@example.com"

    user = db.scalars(select(User).where(User.id == body["id"])).one()
    assert user.password_hash != VALID["password"]
    assert password_hash.verify(VALID["password"], user.password_hash)


@pytest.mark.parametrize(
    "changes, message",
    [
        ({"username": "DANA_1", "email": "other@example.com"}, "That username is already taken."),
        ({"username": "other", "email": "DANA@EXAMPLE.COM"}, "That email is already registered."),
    ],
)
def test_register_rejects_a_taken_username_or_email(api, changes, message):
    assert register(api).status_code == 201

    response = register(api, **changes)

    assert response.status_code == 409
    assert response.json() == {"detail": message}


@pytest.mark.parametrize(
    "field, value",
    [
        ("username", "ab"),
        ("username", "a" * 31),
        ("username", "has space"),
        ("username", "dana\n"),
        ("email", "no-at-sign"),
        ("email", "no@dot"),
        ("email", "two@@example.com"),
        ("email", "null\x00@example.com"),
        ("email", "a" * 250 + "@b.co"),
        ("password", "short"),
        ("password", "a" * 129),
    ],
)
def test_register_rejects_invalid_input(api, field, value):
    response = register(api, **{field: value})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]


def test_validation_errors_do_not_echo_the_password(api):
    response = api.post("/api/auth/register", json={"password": "secret-value"})

    assert response.status_code == 422
    assert "secret-value" not in response.text
