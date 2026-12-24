from datetime import UTC, datetime, timedelta

import jwt
import pytest
from sqlalchemy import delete

from app.config import settings
from app.models import User
from app.security import create_access_token

ACCOUNT = {"username": "dana", "email": "dana@example.com", "password": "a-long-password"}


@pytest.fixture
def user_id(api):
    return api.post("/api/auth/register", json=ACCOUNT).json()["id"]


def me(api, authorization):
    headers = {} if authorization is None else {"Authorization": authorization}
    return api.get("/api/auth/me", headers=headers)


def assert_rejected(response):
    assert response.status_code == 401
    assert response.json() == {"detail": "Not signed in, or your log in has expired."}
    assert response.headers["WWW-Authenticate"] == "Bearer"


def make_token(user_id, secret=None, algorithm="HS256", lifetime=60, without=None):
    claims = {"sub": str(user_id), "exp": datetime.now(UTC) + timedelta(seconds=lifetime)}
    claims.pop(without, None)
    return jwt.encode(claims, secret or settings.jwt_secret, algorithm=algorithm)


def test_me_returns_the_signed_in_user(api, user_id):
    response = me(api, f"Bearer {create_access_token(user_id)}")

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"id", "username", "email", "created_at"}
    assert body["id"] == user_id
    assert body["username"] == "dana"


@pytest.mark.parametrize(
    "authorization", [None, "", "Bearer", "Bearer not-a-token", "Basic ZGFuYTpwYXNz"]
)
def test_me_rejects_a_missing_or_malformed_token(api, authorization):
    assert_rejected(me(api, authorization))


@pytest.mark.parametrize(
    "changes",
    [
        {"lifetime": -1},
        {"secret": "another-secret-that-is-at-least-32-characters"},
        {"algorithm": "HS384"},
        {"without": "exp"},
        {"without": "sub"},
    ],
    ids=["expired", "wrong-secret", "wrong-algorithm", "no-expiry", "no-user"],
)
def test_me_rejects_an_invalid_token(api, user_id, changes):
    assert_rejected(me(api, f"Bearer {make_token(user_id, **changes)}"))


def test_me_rejects_an_unsigned_token(api, user_id):
    claims = {"sub": str(user_id), "exp": datetime.now(UTC) + timedelta(minutes=1)}
    token = jwt.encode(claims, key="", algorithm="none")

    assert_rejected(me(api, f"Bearer {token}"))


def test_me_rejects_a_user_id_that_is_not_a_number(api):
    assert_rejected(me(api, f"Bearer {make_token('dana')}"))


def test_me_rejects_the_token_of_a_deleted_user(api, db, user_id):
    token = create_access_token(user_id)
    db.execute(delete(User).where(User.id == user_id))
    db.commit()

    assert_rejected(me(api, f"Bearer {token}"))
