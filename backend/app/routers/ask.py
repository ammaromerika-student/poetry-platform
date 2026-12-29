import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import asking
from app.database import get_db
from app.indexing import ModelUnavailable
from app.schemas import AskRequest, AskResponse, PublicUser, Source

router = APIRouter(prefix="/ask", tags=["ask"])

logger = logging.getLogger(__name__)


def unavailable(detail: str) -> HTTPException:
    return HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, detail)


@router.post("")
def ask(data: AskRequest, db: Annotated[Session, Depends(get_db)]) -> AskResponse:
    """Answer a question from the poems. It changes nothing, so it needs no log in."""
    try:
        poems = asking.relevant_poems(db, data.question)
        if not poems:
            return AskResponse(answer=asking.NOTHING_FOUND, sources=[])
        messages = asking.prompt(data.question, poems)
        sources = [
            Source(id=poem.id, title=poem.title, author=PublicUser.model_validate(poem.author))
            for poem in poems
        ]
        # Give the database connection back before the slow part.
        db.commit()
        if not asking.busy.acquire(blocking=False):
            raise unavailable("Another question is being answered. Try again shortly.")
        try:
            return AskResponse(answer=asking.generate(messages), sources=sources)
        finally:
            asking.busy.release()
    except ModelUnavailable as error:
        logger.warning("Could not answer a question: %s", error)
        raise unavailable("Asking is not available right now. Try again later.") from None
