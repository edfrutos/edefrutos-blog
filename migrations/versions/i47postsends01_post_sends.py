"""post_sends: registro de envíos de entradas a destinos

Revision ID: i47postsends01
Revises: h46destinations01
Create Date: 2026-12-08

"""
from alembic import op
import sqlalchemy as sa


revision = 'i47postsends01'
down_revision = 'h46destinations01'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'post_sends',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('post_id', sa.Integer(), nullable=False),
        sa.Column('destination_id', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(length=10), nullable=False),
        sa.Column('code', sa.String(length=30), nullable=False),
        sa.Column('action', sa.String(length=10), nullable=True),
        sa.Column('message', sa.String(length=1000), nullable=False),
        sa.Column('remote_id', sa.Integer(), nullable=True),
        sa.Column('remote_url', sa.String(length=500), nullable=True),
        sa.Column('remote_status', sa.String(length=20), nullable=True),
        sa.Column('sent_by', sa.String(length=80), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['post_id'], ['posts.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['destination_id'], ['destinations.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_post_sends_post_id', 'post_sends', ['post_id'])
    op.create_index('ix_post_sends_destination_id', 'post_sends', ['destination_id'])


def downgrade():
    op.drop_index('ix_post_sends_destination_id', table_name='post_sends')
    op.drop_index('ix_post_sends_post_id', table_name='post_sends')
    op.drop_table('post_sends')
