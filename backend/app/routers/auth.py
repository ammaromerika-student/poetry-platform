from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import AccountResponse, RegisterRequest
from app.security import hash_password

router = APIRouter(prefix="/auth", tags=["auth"])

# The unique indexes that registering can break, and what to tell the user.
TAKEN_MESSAGES = {
    "uq_users_username_lower": "That username is already taken.",
    "uq_users_email_lower": "That email is already registered.",
}


@router.post("/register", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, db: Annotated[Session, Depends(get_db)]) -> User:
    user = User(
        username=data.username,
        email=data.email,
        password_hash=hash_password(data.password),
    )
    db.add(user)
    try:
        # The database decides duplicates, so two requests at once cannot both succeed.
        db.commit()
    except IntegrityError as error:
        db.rollback()
        message = TAKEN_MESSAGES.get(error.orig.diag.constraint_name)
        if message is None:
            raise
        raise HTTPException(status.HTTP_409_CONFLICT, message) from error
    return user
