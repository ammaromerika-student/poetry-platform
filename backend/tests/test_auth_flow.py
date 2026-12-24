"""Register, log in and "me" together, as the frontend uses them."""

from sqlalchemy import select

from app.models import User

ACCOUNT = {"username": "Erin", "email": "Erin@Example.com", "password": "a-long-password"}


def test_a_new_user_can_register_log_in_and_be_recognised(api, db):
    registered = api.post("/api/auth/register", json=ACCOUNT)
    logged_in = api.post(
        "/api/auth/login",
        json={"email": ACCOUNT["email"], "password": ACCOUNT["password"]},
    )
    token = logged_in.json()["access_token"]
    me = api.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert [r.status_code for r in (registered, logged_in, me)] == [201, 200, 200]
    assert me.json() == registered.json()

    password_hash = db.scalars(select(User.password_hash).where(User.username == "Erin")).one()
    for response in (registered, logged_in, me):
        assert ACCOUNT["password"] not in response.text
        assert password_hash not in response.text
