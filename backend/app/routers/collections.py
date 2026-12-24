from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import Select, delete, func, select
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
from app.models import Collection, CollectionPoem, Poem, User
from app.routers.poems import existing_poem, poem_page
from app.schemas import (
    CollectionCreate,
    CollectionResponse,
    CollectionUpdate,
    Page,
    PoemResponse,
    PublicUser,
)

router = APIRouter(prefix="/collections", tags=["collections"])

CollectionId = Annotated[int, Path(le=MAX_INT)]


def not_found() -> HTTPException:
    return HTTPException(status.HTTP_404_NOT_FOUND, "Collection not found.")


def select_collections() -> Select:
    """Collections with their owners and poem counts, in one query."""
    poem_count = (
        select(func.count())
        .where(CollectionPoem.collection_id == Collection.id)
        .scalar_subquery()
    )
    return select(Collection, poem_count.label("poem_count")).options(
        joinedload(Collection.owner)
    )


def to_response(collection: Collection, poem_count: int) -> CollectionResponse:
    return CollectionResponse(
        id=collection.id,
        name=collection.name,
        description=collection.description,
        owner=PublicUser.model_validate(collection.owner),
        created_at=collection.created_at,
        poem_count=poem_count,
    )


def collection_response(db: Session, collection_id: int) -> CollectionResponse:
    row = db.execute(select_collections().where(Collection.id == collection_id)).one_or_none()
    if row is None:
        raise not_found()
    return to_response(*row)


def owned_collection(
    collection_id: CollectionId,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(current_user)],
) -> Collection:
    """The collection, only for its owner. Add it to any route that changes one."""
    collection = db.get(Collection, collection_id)
    if collection is None:
        raise not_found()
    if collection.owner_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "This collection is not yours.")
    return collection


@router.get("")
def list_collections(
    db: Annotated[Session, Depends(get_db)],
    pagination: Annotated[Pagination, Depends()],
    owner: FilterText = None,
) -> Page[CollectionResponse]:
    filters = []
    if owner:
        owner_ids = select(User.id).where(func.lower(User.username) == owner.lower())
        filters.append(Collection.owner_id.in_(owner_ids))
    total = db.scalar(select(func.count()).select_from(Collection).where(*filters))
    rows = db.execute(
        select_collections()
        .where(*filters)
        # The id settles the order of collections created at the same moment.
        .order_by(Collection.created_at.desc(), Collection.id.desc())
        .limit(pagination.limit)
        .offset(pagination.offset)
    )
    return Page(items=[to_response(*row) for row in rows], total=total)


@router.get("/{collection_id}")
def read_collection(
    collection_id: CollectionId, db: Annotated[Session, Depends(get_db)]
) -> CollectionResponse:
    return collection_response(db, collection_id)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_collection(
    data: CollectionCreate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(current_user)],
) -> CollectionResponse:
    collection = Collection(owner=user, name=data.name, description=data.description)
    db.add(collection)
    db.commit()
    return collection_response(db, collection.id)


@router.patch("/{collection_id}")
def update_collection(
    data: CollectionUpdate,
    collection: Annotated[Collection, Depends(owned_collection)],
    db: Annotated[Session, Depends(get_db)],
) -> CollectionResponse:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(collection, field, value)
    db.commit()
    return collection_response(db, collection.id)


@router.delete("/{collection_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_collection(
    collection: Annotated[Collection, Depends(owned_collection)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    # The database removes its links to poems. The poems themselves are kept.
    db.delete(collection)
    db.commit()


@router.get("/{collection_id}/poems")
def list_collection_poems(
    collection_id: CollectionId,
    db: Annotated[Session, Depends(get_db)],
    viewer: Annotated[User | None, Depends(optional_user)],
    pagination: Annotated[Pagination, Depends()],
) -> Page[PoemResponse]:
    """The collection's poems, in the order they were added."""
    if db.get(Collection, collection_id) is None:
        raise not_found()
    return poem_page(
        db,
        viewer,
        pagination,
        filters=[
            CollectionPoem.poem_id == Poem.id,
            CollectionPoem.collection_id == collection_id,
        ],
        order_by=(CollectionPoem.created_at, CollectionPoem.poem_id),
    )


@router.put("/{collection_id}/poems/{poem_id}")
def add_poem(
    collection: Annotated[Collection, Depends(owned_collection)],
    poem: Annotated[Poem, Depends(existing_poem)],
    db: Annotated[Session, Depends(get_db)],
) -> CollectionResponse:
    # Adding it again changes nothing, so it keeps its place.
    db.execute(
        insert(CollectionPoem)
        .values(collection_id=collection.id, poem_id=poem.id)
        .on_conflict_do_nothing()
    )
    db.commit()
    return collection_response(db, collection.id)


@router.delete("/{collection_id}/poems/{poem_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_poem(
    collection: Annotated[Collection, Depends(owned_collection)],
    poem: Annotated[Poem, Depends(existing_poem)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    db.execute(
        delete(CollectionPoem).where(
            CollectionPoem.collection_id == collection.id,
            CollectionPoem.poem_id == poem.id,
        )
    )
    db.commit()
