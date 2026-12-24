from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy import ColumnElement, Select, func, null, or_, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import MAX_INT, Pagination, optional_user
from app.models import Poem, Reaction, User
from app.schemas import Page, PoemResponse, PublicUser

router = APIRouter(prefix="/poems", tags=["poems"])

# Text to filter by. PostgreSQL cannot hold null characters, so they are refused.
FilterText = Annotated[str | None, Query(max_length=100, pattern=r"^[^\x00]*$")]

REACTION_NAMES = {True: "like", False: "dislike", None: None}


def reaction_count(is_like: bool) -> ColumnElement[int]:
    return (
        select(func.count())
        .where(Reaction.poem_id == Poem.id, Reaction.is_like == is_like)
        .scalar_subquery()
    )


def select_poems(viewer: User | None) -> Select:
    """Poems with their authors, counts and the viewer's reaction, in one query."""
    if viewer is None:
        my_reaction = null()
    else:
        my_reaction = (
            select(Reaction.is_like)
            .where(Reaction.poem_id == Poem.id, Reaction.user_id == viewer.id)
            .scalar_subquery()
        )
    return select(
        Poem,
        reaction_count(True).label("like_count"),
        reaction_count(False).label("dislike_count"),
        my_reaction.label("is_like"),
    ).options(joinedload(Poem.author))


def to_response(poem: Poem, like_count: int, dislike_count: int, is_like: bool | None):
    return PoemResponse(
        id=poem.id,
        title=poem.title,
        body=poem.body,
        author=PublicUser.model_validate(poem.author),
        created_at=poem.created_at,
        updated_at=poem.updated_at,
        like_count=like_count,
        dislike_count=dislike_count,
        my_reaction=REACTION_NAMES[is_like],
    )


def poem_page(
    db: Session,
    viewer: User | None,
    pagination: Pagination,
    filters: list[ColumnElement[bool]],
) -> Page[PoemResponse]:
    """A page of the poems matching every filter, newest first."""
    total = db.scalar(select(func.count()).select_from(Poem).where(*filters))
    rows = db.execute(
        select_poems(viewer)
        .where(*filters)
        # The id settles the order of poems created at the same moment.
        .order_by(Poem.created_at.desc(), Poem.id.desc())
        .limit(pagination.limit)
        .offset(pagination.offset)
    )
    return Page(items=[to_response(*row) for row in rows], total=total)


@router.get("")
def list_poems(
    db: Annotated[Session, Depends(get_db)],
    viewer: Annotated[User | None, Depends(optional_user)],
    pagination: Annotated[Pagination, Depends()],
    author: FilterText = None,
    q: FilterText = None,
) -> Page[PoemResponse]:
    filters = []
    if author:
        author_ids = select(User.id).where(func.lower(User.username) == author.lower())
        filters.append(Poem.author_id.in_(author_ids))
    if q:
        # autoescape searches for % and _ as written.
        filters.append(
            or_(
                Poem.title.icontains(q, autoescape=True),
                Poem.body.icontains(q, autoescape=True),
            )
        )
    return poem_page(db, viewer, pagination, filters)


@router.get("/{poem_id}")
def read_poem(
    poem_id: Annotated[int, Path(le=MAX_INT)],
    db: Annotated[Session, Depends(get_db)],
    viewer: Annotated[User | None, Depends(optional_user)],
) -> PoemResponse:
    row = db.execute(select_poems(viewer).where(Poem.id == poem_id)).one_or_none()
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Poem not found.")
    return to_response(*row)
