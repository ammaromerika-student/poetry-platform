"""The search index for asking about poems: one embedding per poem, made by Ollama.

Run python -m app.indexing to index every poem that is missing or out of date.
"""

import hashlib
import logging

import httpx
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.models import EMBEDDING_SIZE, Poem, PoemEmbedding

EMBEDDING_MODEL = "nomic-embed-text"

logger = logging.getLogger(__name__)


class ModelUnavailable(Exception):
    """Ollama could not be reached, or did not give a usable answer."""


def embed(text: str, timeout: float = 10) -> list[float]:
    try:
        response = httpx.post(
            f"{settings.ollama_url}/api/embed",
            json={"model": EMBEDDING_MODEL, "input": text},
            timeout=httpx.Timeout(timeout, connect=2),
        )
        response.raise_for_status()
        [embedding] = response.json()["embeddings"]
    except (httpx.HTTPError, KeyError, TypeError, ValueError) as error:
        raise ModelUnavailable(str(error)) from error
    if len(embedding) != EMBEDDING_SIZE:
        raise ModelUnavailable(f"Expected {EMBEDDING_SIZE} numbers, got {len(embedding)}.")
    return embedding


def document(poem: Poem) -> str:
    # nomic-embed-text expects this prefix on the texts that are searched.
    return f"search_document: {poem.title}\n\n{poem.body}"


def store(db: Session, poem: Poem, timeout: float = 10) -> bool:
    """Index one poem, unless its entry is up to date. Return True if it changed."""
    text = document(poem)
    content_hash = hashlib.sha256(f"{EMBEDDING_MODEL}\n{text}".encode()).hexdigest()
    current = db.scalar(
        select(PoemEmbedding.content_hash).where(PoemEmbedding.poem_id == poem.id)
    )
    if current == content_hash:
        return False
    values = {"embedding": embed(text, timeout), "content_hash": content_hash}
    db.execute(
        insert(PoemEmbedding)
        .values(poem_id=poem.id, **values)
        .on_conflict_do_update(index_elements=[PoemEmbedding.poem_id], set_=values)
    )
    db.commit()
    return True


def index_poem(db: Session, poem: Poem) -> None:
    """Call after saving a poem. It never stops the save: the command catches up."""
    try:
        store(db, poem)
    except ModelUnavailable as error:
        logger.warning("Poem %s is not indexed yet: %s", poem.id, error)


def index_outdated(db: Session) -> int:
    """Index every poem that needs it, and return how many did."""
    poems = db.scalars(select(Poem).order_by(Poem.id)).all()
    # The first request can be slow while Ollama loads the model.
    return sum(store(db, poem, timeout=120) for poem in poems)


def main() -> None:
    with SessionLocal() as db:
        try:
            print(f"Indexed {index_outdated(db)} poems.")
        except ModelUnavailable as error:
            raise SystemExit(f"Could not index: is Ollama running with its model? {error}")


if __name__ == "__main__":
    main()
