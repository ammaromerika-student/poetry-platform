from datetime import datetime
from typing import Annotated, Generic, Literal, TypeVar

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints


# A simple shape check: name@domain.tld, without spaces or null characters.
# Lower-cased after checking, so the case typed never matters.
Email = Annotated[
    str,
    Field(max_length=254, pattern=r"^[^@\s\x00]+@[^@\s\x00]+\.[^@\s\x00]+$"),
    AfterValidator(str.lower),
]


PoemTitle = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=200, pattern=r"^[^\x00]*$"
    ),
]
# Not stripped, so indentation is kept. It needs a character that is not a space.
PoemBody = Annotated[
    str, Field(max_length=1000, pattern=r"^[^\x00]*[^\s\x00][^\x00]*$")
]


class PoemCreate(BaseModel):
    title: PoemTitle
    body: PoemBody


class PoemUpdate(BaseModel):
    """Only the fields sent are changed. Neither can be set to null."""

    # Pydantic does not check defaults, so None means "not sent" and nothing else.
    title: PoemTitle = None
    body: PoemBody = None


CollectionName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=100, pattern=r"^[^\x00]*$"
    ),
]
# Blank means there is no description.
CollectionDescription = Annotated[
    str | None,
    Field(max_length=500, pattern=r"^[^\x00]*$"),
    AfterValidator(lambda text: text if text and text.strip() else None),
]


class CollectionCreate(BaseModel):
    name: CollectionName
    description: CollectionDescription = None


class CollectionUpdate(BaseModel):
    """Only the fields sent are changed. Only the description can be set to null."""

    name: CollectionName = None
    description: CollectionDescription = None


class RegisterRequest(BaseModel):
    username: str = Field(pattern=r"^[A-Za-z0-9_]{3,30}$")
    email: Email
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: Email
    # No minimum: a wrong password is a failed log in, not invalid input.
    password: str = Field(max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class AccountResponse(BaseModel):
    """A user as shown to themselves. Never use it for other users: it has the email."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    created_at: datetime


Item = TypeVar("Item")


class Page(BaseModel, Generic[Item]):
    """One page of a list. `total` counts every match, not only this page."""

    items: list[Item]
    total: int


class PublicUser(BaseModel):
    """Another user, as anyone may see them."""

    model_config = ConfigDict(from_attributes=True)

    username: str


class ProfileResponse(BaseModel):
    """A user's public profile, with no email."""

    username: str
    created_at: datetime
    poem_count: int
    follower_count: int
    following_count: int
    is_following: bool


ReactionName = Literal["like", "dislike"]


class ReactionRequest(BaseModel):
    reaction: ReactionName


class PoemResponse(BaseModel):
    id: int
    title: str
    body: str
    author: PublicUser
    created_at: datetime
    updated_at: datetime
    like_count: int
    dislike_count: int
    my_reaction: ReactionName | None


class CollectionResponse(BaseModel):
    id: int
    name: str
    description: str | None
    owner: PublicUser
    created_at: datetime
    poem_count: int


class AskRequest(BaseModel):
    question: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True, min_length=1, max_length=300, pattern=r"^[^\x00]*$"
        ),
    ]


class Source(BaseModel):
    """A poem an answer was written from."""

    id: int
    title: str
    author: PublicUser


class AskResponse(BaseModel):
    answer: str
    sources: list[Source]
