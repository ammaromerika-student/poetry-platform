from alembic import context
from sqlalchemy import create_engine, pool

from app.config import settings
from app.models import Base

# The tests pass their own database address; otherwise use the app's.
database_url = context.config.attributes.get("database_url", settings.database_url)


def run_migrations() -> None:
    engine = create_engine(database_url, poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()


run_migrations()
