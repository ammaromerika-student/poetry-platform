from app.models import User


def make_user(username="amal", email=None):
    email = email or f"{username}@example.com"
    return User(username=username, email=email, password_hash="not-a-real-hash")
