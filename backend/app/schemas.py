from datetime import datetime
from typing import Annotated, Generic, Literal, TypeVar

from pydantic import AfterValidator, BaseModel, ConfigDict, Field


# A simple shape check: name@domain.tld, without spaces or null characters.
# Lower-cased after checking, so the case typed never matters.
Email = Annotated[
    str,
    Field(max_length=254, pattern=r"^[^@\s\x00]+@[^@\s\x00]+\.[^@\s\x00]+$"),
    AfterValidator(str.lower),
]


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


class PoemResponse(BaseModel):
    id: int
    title: str
    body: str
    author: PublicUser
    created_at: datetime
    updated_at: datetime
    like_count: int
    dislike_count: int
    my_reaction: Literal["like", "dislike"] | None
