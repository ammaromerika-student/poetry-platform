from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import ColumnElement, delete, exists, false, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import current_user, optional_user
from app.models import Follow, Poem, User
from app.schemas import ProfileResponse

router = APIRouter(prefix="/users", tags=["users"])


def named_user(username: str, db: Annotated[Session, Depends(get_db)]) -> User:
    """The user with this username, ignoring case."""
    user = None
    # PostgreSQL cannot hold null characters, so no username has one.
    if "\x00" not in username:
        query = select(User).where(func.lower(User.username) == username.lower())
        user = db.scalars(query).one_or_none()
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found.")
    return user


def count(*filters: ColumnElement[bool]) -> ColumnElement[int]:
    return select(func.count()).where(*filters).scalar_subquery()


def profile_response(db: Session, viewer: User | None, user: User) -> ProfileResponse:
    if viewer is None:
        is_following = false()
    else:
        is_following = exists().where(
            Follow.follower_id == viewer.id, Follow.followed_id == user.id
        )
    counts = db.execute(
        select(
            count(Poem.author_id == user.id).label("poem_count"),
            count(Follow.followed_id == user.id).label("follower_count"),
            count(Follow.follower_id == user.id).label("following_count"),
            is_following.label("is_following"),
        )
    ).one()
    return ProfileResponse(
        username=user.username, created_at=user.created_at, **counts._mapping
    )


@router.get("/{username}")
def read_profile(
    viewer: Annotated[User | None, Depends(optional_user)],
    user: Annotated[User, Depends(named_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ProfileResponse:
    return profile_response(db, viewer, user)


@router.put("/{username}/follow")
def follow(
    viewer: Annotated[User, Depends(current_user)],
    user: Annotated[User, Depends(named_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ProfileResponse:
    if user.id == viewer.id:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, "You cannot follow yourself."
        )
    # Following twice changes nothing, even if both requests arrive at once.
    db.execute(
        insert(Follow)
        .values(follower_id=viewer.id, followed_id=user.id)
        .on_conflict_do_nothing()
    )
    db.commit()
    return profile_response(db, viewer, user)


@router.delete("/{username}/follow", status_code=status.HTTP_204_NO_CONTENT)
def unfollow(
    viewer: Annotated[User, Depends(current_user)],
    user: Annotated[User, Depends(named_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    db.execute(
        delete(Follow).where(Follow.follower_id == viewer.id, Follow.followed_id == user.id)
    )
    db.commit()
