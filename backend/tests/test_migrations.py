from alembic import command
from sqlalchemy import inspect

from tests.database import alembic_config

TABLES = {"users", "poems", "reactions", "follows", "collections", "collection_poems", "poem_embeddings"}


def table_names(engine):
    return set(inspect(engine).get_table_names())


def test_migrations_roll_back_to_empty_and_apply_again(test_engine):
    config = alembic_config(test_engine.url.render_as_string(hide_password=False))
    try:
        command.downgrade(config, "base")
        assert table_names(test_engine) == {"alembic_version"}
    finally:
        command.upgrade(config, "head")

    assert table_names(test_engine) == TABLES | {"alembic_version"}


def test_models_match_the_migrations(test_engine):
    # Raises if Alembic would generate a new migration.
    command.check(alembic_config(test_engine.url.render_as_string(hide_password=False)))
