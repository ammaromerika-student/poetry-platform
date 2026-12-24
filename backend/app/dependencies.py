from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException, Query, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.security import read_access_token

# auto_error=False so that every failure gets the same response below.
bearer = HTTPBearer(auto_error=False)


def current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """The signed-in user. Add it to any route that needs a log in."""
    user_id = read_access_token(credentials.credentials) if credentials else None
    user = db.get(User, user_id) if user_id is not None else None
    if user is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Not signed in, or your log in has expired.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def optional_user(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    db: Annotated[Session, Depends(get_db)],
) -> User | None:
    """The signed-in user, or None for a visitor. A bad token is still rejected."""
    if "Authorization" not in request.headers:
        return None
    return current_user(credentials, db)


# Text to filter a list by. PostgreSQL cannot hold null characters, so they are refused.
FilterText = Annotated[str | None, Query(max_length=100, pattern=r"^[^\x00]*$")]

# The largest id or offset the database's integer type holds.
MAX_INT = 2**31 - 1


@dataclass
class Pagination:
    """The limit and offset that every list endpoint accepts."""

    limit: Annotated[int, Query(ge=1, le=100)] = 20
    offset: Annotated[int, Query(ge=0, le=MAX_INT)] = 0
