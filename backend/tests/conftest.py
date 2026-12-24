import os

# Set before the app is imported, so tests never depend on a local .env file.
os.environ["DATABASE_URL"] = "postgresql+psycopg://test:test@127.0.0.1:1/test"
os.environ["CORS_ORIGINS"] = "http://localhost:5173, http://example.test"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.config import settings
from app.main import app
from tests.database import create_if_missing, migrate

# Matches docker-compose.yml, for when TEST_DATABASE_URL is not set.
DEFAULT_TEST_DATABASE_URL = "postgresql+psycopg://poetry:poetry@127.0.0.1:5433/poetry_test"


@pytest.fixture(scope="session")
def test_engine():
    """The migrated test database. Only tests that ask for it need PostgreSQL."""
    url = settings.test_database_url or DEFAULT_TEST_DATABASE_URL
    create_if_missing(url)
    migrate(url)
    engine = create_engine(url)
    yield engine
    engine.dispose()


@pytest.fixture
def db(test_engine):
    """A session whose changes are undone after the test, even if it commits."""
    with test_engine.connect() as connection:
        transaction = connection.begin()
        with Session(bind=connection, join_transaction_mode="create_savepoint") as session:
            yield session
        transaction.rollback()


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
