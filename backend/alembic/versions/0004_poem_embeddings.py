"""poem embeddings

Revision ID: 0004
Revises: 0003
"""

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

revision = '0004'
down_revision = '0003'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute('CREATE EXTENSION IF NOT EXISTS vector')
    op.create_table('poem_embeddings',
    sa.Column('poem_id', sa.Integer(), nullable=False),
    sa.Column('embedding', Vector(768), nullable=False),
    sa.Column('content_hash', sa.String(length=64), nullable=False),
    sa.ForeignKeyConstraint(['poem_id'], ['poems.id'], name=op.f('fk_poem_embeddings_poem_id_poems'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('poem_id', name=op.f('pk_poem_embeddings'))
    )


def downgrade() -> None:
    op.drop_table('poem_embeddings')
    op.execute('DROP EXTENSION vector')
