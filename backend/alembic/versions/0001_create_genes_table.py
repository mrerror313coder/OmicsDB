"""create genes table

Revision ID: 0001_create_genes_table
Revises:
Create Date: 2026-01-10 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_create_genes_table'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'genes',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('query', sa.Text, nullable=True),
        sa.Column('seq_id', sa.Text, nullable=True),
        sa.Column('sequence', sa.Text, nullable=False),
        sa.Column('gc_content', sa.Numeric, nullable=True),
        sa.Column('length', sa.Integer, nullable=True),
    )
    op.create_index(op.f('ix_genes_seq_id'), 'genes', ['seq_id'], unique=False)


def downgrade():
    op.drop_index(op.f('ix_genes_seq_id'), table_name='genes')
    op.drop_table('genes')



