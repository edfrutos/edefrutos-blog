"""post_sends.content_hash y destinations.omit_repeated_image

Revision ID: k51sendsync01
Revises: j49sitesettings01
Create Date: 2026-12-28

"""
from alembic import op
import sqlalchemy as sa


revision = 'k51sendsync01'
down_revision = 'j49sitesettings01'
branch_labels = None
depends_on = None


def upgrade():
    # Nula en los envíos anteriores: no se sabe qué contenido salió.
    op.add_column('post_sends', sa.Column('content_hash', sa.String(length=64), nullable=True))
    # Marcada, como venía saliendo la casilla hasta ahora.
    op.add_column(
        'destinations',
        sa.Column('omit_repeated_image', sa.Boolean(), nullable=False, server_default=sa.true()),
    )


def downgrade():
    # batch_alter_table: SQLite no admite DROP COLUMN directo en todas las versiones.
    with op.batch_alter_table('destinations') as batch_op:
        batch_op.drop_column('omit_repeated_image')
    with op.batch_alter_table('post_sends') as batch_op:
        batch_op.drop_column('content_hash')
