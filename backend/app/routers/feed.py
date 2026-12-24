from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import Pagination, current_user
from app.models import Follow, Poem, User
from app.routers.poems import poem_page
from app.schemas import Page, PoemResponse

router = APIRouter(tags=["feed"])


@router.get("/feed")
def read_feed(
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
    pagination: Annotated[Pagination, Depends()],
) -> Page[PoemResponse]:
    """Poems by the users you follow, newest first."""
    followed = select(Follow.followed_id).where(Follow.follower_id == user.id)
    return poem_page(db, user, pagination, [Poem.author_id.in_(followed)])
