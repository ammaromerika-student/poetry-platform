from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy import ColumnElement, Select, delete, func, null, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import (
    MAX_INT,
    FilterText,
    Pagination,
    current_user,
    optional_user,
)
from app.indexing import index_poem
from app.models import Poem, Reaction, User
from app.schemas import (
    Page,
    PoemCreate,
    PoemResponse,
    PoemUpdate,
    PublicUser,
    ReactionRequest,
)

router = APIRouter(prefix="/poems", tags=["poems"])

PoemId = Annotated[int, Path(le=MAX_INT)]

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
    order_by: tuple[ColumnElement, ...] = (Poem.created_at.desc(), Poem.id.desc()),
) -> Page[PoemResponse]:
    """A page of the poems matching every filter, newest first unless told otherwise."""
    total = db.scalar(select(func.count()).select_from(Poem).where(*filters))
    rows = db.execute(
        select_poems(viewer)
        .where(*filters)
        # Each order ends with an id, which settles ties in the time.
        .order_by(*order_by)
        .limit(pagination.limit)
        .offset(pagination.offset)
    )
    return Page(items=[to_response(*row) for row in rows], total=total)


def not_found() -> HTTPException:
    return HTTPException(status.HTTP_404_NOT_FOUND, "Poem not found.")


def poem_response(db: Session, viewer: User | None, poem_id: int) -> PoemResponse:
    row = db.execute(select_poems(viewer).where(Poem.id == poem_id)).one_or_none()
    if row is None:
        raise not_found()
    return to_response(*row)


def owned_poem(
    poem_id: PoemId,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(current_user)],
) -> Poem:
    """The poem, only for its author. Add it to any route that changes a poem."""
    poem = db.get(Poem, poem_id)
    if poem is None:
        raise not_found()
    if poem.author_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "This poem is not yours.")
    return poem


def existing_poem(poem_id: PoemId, db: Annotated[Session, Depends(get_db)]) -> Poem:
    poem = db.get(Poem, poem_id)
    if poem is None:
        raise not_found()
    return poem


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
    poem_id: PoemId,
    db: Annotated[Session, Depends(get_db)],
    viewer: Annotated[User | None, Depends(optional_user)],
) -> PoemResponse:
    return poem_response(db, viewer, poem_id)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_poem(
    data: PoemCreate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(current_user)],
) -> PoemResponse:
    poem = Poem(author=user, title=data.title, body=data.body)
    db.add(poem)
    db.commit()
    index_poem(db, poem)
    return poem_response(db, user, poem.id)


@router.patch("/{poem_id}")
def update_poem(
    data: PoemUpdate,
    poem: Annotated[Poem, Depends(owned_poem)],
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(current_user)],
) -> PoemResponse:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(poem, field, value)
    db.commit()
    index_poem(db, poem)
    return poem_response(db, user, poem.id)


@router.delete("/{poem_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_poem(
    poem: Annotated[Poem, Depends(owned_poem)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    # The database removes its reactions and places in collections.
    db.delete(poem)
    db.commit()


@router.put("/{poem_id}/reaction")
def set_reaction(
    data: ReactionRequest,
    user: Annotated[User, Depends(current_user)],
    poem: Annotated[Poem, Depends(existing_poem)],
    db: Annotated[Session, Depends(get_db)],
) -> PoemResponse:
    is_like = data.reaction == "like"
    # One statement, so two requests at once cannot both try to insert.
    db.execute(
        insert(Reaction)
        .values(user_id=user.id, poem_id=poem.id, is_like=is_like)
        .on_conflict_do_update(
            index_elements=[Reaction.user_id, Reaction.poem_id],
            set_={"is_like": is_like},
        )
    )
    db.commit()
    return poem_response(db, user, poem.id)


@router.delete("/{poem_id}/reaction", status_code=status.HTTP_204_NO_CONTENT)
def clear_reaction(
    user: Annotated[User, Depends(current_user)],
    poem: Annotated[Poem, Depends(existing_poem)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    db.execute(delete(Reaction).where(Reaction.user_id == user.id, Reaction.poem_id == poem.id))
    db.commit()
