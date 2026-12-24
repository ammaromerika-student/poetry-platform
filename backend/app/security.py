from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.config import settings

JWT_ALGORITHM = "HS256"

# Argon2 with the library's recommended settings.
password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return password_hash.verify(password, hashed)


def create_access_token(user_id: int) -> str:
    expires = datetime.now(UTC) + timedelta(minutes=settings.jwt_expire_minutes)
    claims = {"sub": str(user_id), "exp": expires}
    return jwt.encode(claims, settings.jwt_secret, algorithm=JWT_ALGORITHM)


def read_access_token(token: str) -> int | None:
    """The user id in the token, or None if the token is invalid or has expired."""
    try:
        claims = jwt.decode(
            token,
            settings.jwt_secret,
            # Only this algorithm, whatever the token's header claims.
            algorithms=[JWT_ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
        return int(claims["sub"])
    except (jwt.InvalidTokenError, ValueError):
        return None
