from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

ALEMBIC_INI = Path(__file__).resolve().parent.parent / "alembic.ini"


def require_test_database(url: str) -> None:
    """Stop the tests from ever touching development or live data."""
    name = make_url(url).database
    if not name or not name.endswith("_test"):
        raise RuntimeError(
            f"Refusing to test against database {name!r}: "
            "the name in TEST_DATABASE_URL must end in _test."
        )


def create_if_missing(url: str) -> None:
    require_test_database(url)
    target = make_url(url)
    # CREATE DATABASE cannot run in a transaction, or from the missing database.
    engine = create_engine(
        target.set(database="postgres"),
        isolation_level="AUTOCOMMIT",
        connect_args={"connect_timeout": 3},
    )
    try:
        with engine.connect() as connection:
            exists = connection.scalar(
                text("SELECT 1 FROM pg_database WHERE datname = :name"),
                {"name": target.database},
            )
            if not exists:
                quoted = engine.dialect.identifier_preparer.quote(target.database)
                connection.execute(text(f"CREATE DATABASE {quoted}"))
    finally:
        engine.dispose()


def alembic_config(url: str) -> Config:
    require_test_database(url)
    config = Config(ALEMBIC_INI)
    config.attributes["database_url"] = url
    return config


def migrate(url: str) -> None:
    command.upgrade(alembic_config(url), "head")
