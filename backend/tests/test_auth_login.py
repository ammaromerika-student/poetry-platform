import time

import jwt
import pytest
from pydantic import ValidationError

from app.config import Settings, settings

ACCOUNT = {"username": "dana", "email": "dana@example.com", "password": "a-long-password"}


@pytest.fixture
def user_id(api):
    response = api.post("/api/auth/register", json=ACCOUNT)
    return response.json()["id"]


def log_in(api, email=ACCOUNT["email"], password=ACCOUNT["password"]):
    return api.post("/api/auth/login", json={"email": email, "password": password})


@pytest.mark.parametrize("email", ["dana@example.com", "DANA@Example.COM"])
def test_log_in_returns_a_token_for_the_user(api, user_id, email):
    before = time.time()

    response = log_in(api, email=email)

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    claims = jwt.decode(
        response.json()["access_token"], settings.jwt_secret, algorithms=["HS256"]
    )
    assert claims["sub"] == str(user_id)
    assert claims["exp"] == pytest.approx(before + 60 * 60, abs=5)


@pytest.mark.parametrize(
    "changes",
    [{"password": "wrong-password"}, {"password": "x"}, {"email": "nobody@example.com"}],
)
def test_log_in_rejects_wrong_details_with_one_message(api, user_id, changes):
    response = log_in(api, **changes)

    assert response.status_code == 401
    assert response.json() == {"detail": "Wrong email or password."}


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"email": "dana@example.com"},
        {"email": "not-an-email", "password": "a-long-password"},
        {"email": "dana@example.com", "password": "a" * 129},
    ],
)
def test_log_in_rejects_invalid_input(api, body):
    assert api.post("/api/auth/login", json=body).status_code == 422


@pytest.mark.parametrize("secret", [None, "too-short"])
def test_settings_require_a_long_enough_jwt_secret(monkeypatch, secret):
    if secret is None:
        monkeypatch.delenv("JWT_SECRET")
    else:
        monkeypatch.setenv("JWT_SECRET", secret)

    with pytest.raises(ValidationError, match="jwt_secret"):
        Settings(_env_file=None)
