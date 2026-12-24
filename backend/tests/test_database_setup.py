import pytest
from sqlalchemy import text

from tests.database import require_test_database

SERVER = "postgresql+psycopg://user:password@127.0.0.1:5433"


@pytest.mark.parametrize("path", ["/poetry", "/poetry_test_copy", ""])
def test_refuses_a_database_not_named_test(path):
    with pytest.raises(RuntimeError, match="must end in _test"):
        require_test_database(SERVER + path)


def test_accepts_a_test_database():
    require_test_database(SERVER + "/poetry_test")


def test_session_uses_the_migrated_test_database(db):
    assert db.scalar(text("SELECT current_database()")).endswith("_test")
    assert db.scalar(text("SELECT to_regclass('alembic_version')")) is not None


def test_committed_changes_are_undone(test_engine, db):
    db.execute(text("CREATE TABLE rollback_probe (id integer)"))
    db.commit()

    with test_engine.connect() as other:
        assert other.scalar(text("SELECT to_regclass('rollback_probe')")) is None
