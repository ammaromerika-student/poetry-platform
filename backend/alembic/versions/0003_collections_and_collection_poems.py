"""collections and collection poems

Revision ID: 0003
Revises: 0002
"""

from alembic import op
import sqlalchemy as sa

revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('collections',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('owner_id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=100), nullable=False),
    sa.Column('description', sa.String(length=500), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['owner_id'], ['users.id'], name=op.f('fk_collections_owner_id_users'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_collections'))
    )
    op.create_index(op.f('ix_collections_owner_id'), 'collections', ['owner_id'], unique=False)
    op.create_table('collection_poems',
    sa.Column('collection_id', sa.Integer(), nullable=False),
    sa.Column('poem_id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['collection_id'], ['collections.id'], name=op.f('fk_collection_poems_collection_id_collections'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['poem_id'], ['poems.id'], name=op.f('fk_collection_poems_poem_id_poems'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('collection_id', 'poem_id', name=op.f('pk_collection_poems'))
    )
    op.create_index(op.f('ix_collection_poems_poem_id'), 'collection_poems', ['poem_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_collection_poems_poem_id'), table_name='collection_poems')
    op.drop_table('collection_poems')
    op.drop_index(op.f('ix_collections_owner_id'), table_name='collections')
    op.drop_table('collections')
