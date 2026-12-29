from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    MetaData,
    String,
    Text,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

# How many numbers the embedding model gives for a text.
EMBEDDING_SIZE = 768

# Predictable constraint names, so migrations can refer to them.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def timestamp() -> Mapped[datetime]:
    """A time with time zone, set by the database when the row is created."""
    return mapped_column(DateTime(timezone=True), server_default=func.now())


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(30))
    email: Mapped[str] = mapped_column(String(254))
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = timestamp()

    # passive_deletes leaves deleting the poems to the database.
    poems: Mapped[list["Poem"]] = relationship(
        back_populates="author", cascade="all, delete-orphan", passive_deletes=True
    )
    reactions: Mapped[list["Reaction"]] = relationship(
        back_populates="user", cascade="all, delete-orphan", passive_deletes=True
    )
    collections: Mapped[list["Collection"]] = relationship(
        back_populates="owner", cascade="all, delete-orphan", passive_deletes=True
    )
    # Many-to-many between users, through the follows table.
    following: Mapped[list["User"]] = relationship(
        secondary="follows",
        primaryjoin="User.id == Follow.follower_id",
        secondaryjoin="User.id == Follow.followed_id",
        back_populates="followers",
        passive_deletes=True,
    )
    followers: Mapped[list["User"]] = relationship(
        secondary="follows",
        primaryjoin="User.id == Follow.followed_id",
        secondaryjoin="User.id == Follow.follower_id",
        back_populates="following",
        passive_deletes=True,
    )


# Unique ignoring case, so "Amal" and "amal" cannot both exist.
Index("uq_users_username_lower", func.lower(User.username), unique=True)
Index("uq_users_email_lower", func.lower(User.email), unique=True)


class Poem(Base):
    __tablename__ = "poems"

    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = timestamp()
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    author: Mapped[User] = relationship(back_populates="poems")
    reactions: Mapped[list["Reaction"]] = relationship(
        back_populates="poem", cascade="all, delete-orphan", passive_deletes=True
    )
    collections: Mapped[list["Collection"]] = relationship(
        secondary="collection_poems", back_populates="poems", passive_deletes=True
    )


class Reaction(Base):
    """A like or dislike. The primary key allows one per user and poem."""

    __tablename__ = "reactions"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    poem_id: Mapped[int] = mapped_column(
        ForeignKey("poems.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    is_like: Mapped[bool]
    created_at: Mapped[datetime] = timestamp()

    user: Mapped[User] = relationship(back_populates="reactions")
    poem: Mapped[Poem] = relationship(back_populates="reactions")


class Follow(Base):
    __tablename__ = "follows"
    __table_args__ = (
        CheckConstraint("follower_id <> followed_id", name="no_self_follow"),
    )

    follower_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    followed_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    created_at: Mapped[datetime] = timestamp()


class Collection(Base):
    __tablename__ = "collections"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = timestamp()

    owner: Mapped[User] = relationship(back_populates="collections")
    # Many-to-many with poems, through the collection_poems table.
    poems: Mapped[list[Poem]] = relationship(
        secondary="collection_poems", back_populates="collections", passive_deletes=True
    )


class CollectionPoem(Base):
    """A poem's place in a collection. The primary key allows it once."""

    __tablename__ = "collection_poems"

    collection_id: Mapped[int] = mapped_column(
        ForeignKey("collections.id", ondelete="CASCADE"), primary_key=True
    )
    poem_id: Mapped[int] = mapped_column(
        ForeignKey("poems.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    created_at: Mapped[datetime] = timestamp()


class PoemEmbedding(Base):
    """A poem's entry in the search index. The database deletes it with the poem."""

    __tablename__ = "poem_embeddings"

    poem_id: Mapped[int] = mapped_column(
        ForeignKey("poems.id", ondelete="CASCADE"), primary_key=True
    )
    embedding = mapped_column(Vector(EMBEDDING_SIZE), nullable=False)
    # Tells whether the poem has changed since it was indexed.
    content_hash: Mapped[str] = mapped_column(String(64))
