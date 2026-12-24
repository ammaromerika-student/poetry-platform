from app.models import User
from app.security import create_access_token


def make_user(username="amal", email=None):
    email = email or f"{username}@example.com"
    return User(username=username, email=email, password_hash="not-a-real-hash")


def signed_in(user):
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}
