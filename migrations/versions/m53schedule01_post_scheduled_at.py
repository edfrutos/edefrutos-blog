"""posts.scheduled_at: fecha de publicación programada

Revision ID: m53schedule01
Revises: l52publicablog01
Create Date: 2026-12-30

"""
from alembic import op
import sqlalchemy as sa


revision = 'm53schedule01'
down_revision = 'l52publicablog01'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('posts', sa.Column('scheduled_at', sa.DateTime(), nullable=True))
    op.create_index('ix_posts_scheduled_at', 'posts', ['scheduled_at'])


def downgrade():
    # Las entradas programadas se quedan como borradores.
    op.drop_index('ix_posts_scheduled_at', table_name='posts')
    # batch_alter_table: SQLite no admite DROP COLUMN directo en todas las versiones.
    with op.batch_alter_table('posts') as batch_op:
        batch_op.drop_column('scheduled_at')
