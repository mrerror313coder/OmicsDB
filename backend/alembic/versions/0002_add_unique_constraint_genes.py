"""add unique constraint on genes

Revision ID: 0002_add_unique_constraint_genes
Revises: 0001_create_genes_table
Create Date: 2026-01-11 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0002_add_unique_constraint_genes'
down_revision = '0001_create_genes_table'
branch_labels = None
depends_on = None


def upgrade():
    # Add a unique constraint to prevent duplicate rows with same query, seq_id, sequence
    op.create_index('ux_genes_query_seqid_sequence', 'genes', ['query', 'seq_id', 'sequence'], unique=True)


def downgrade():
    op.drop_index('ux_genes_query_seqid_sequence', table_name='genes' )