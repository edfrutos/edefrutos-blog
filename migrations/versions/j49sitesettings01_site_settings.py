"""site_settings: nombre, descripción y presentación del blog

Revision ID: j49sitesettings01
Revises: i47postsends01
Create Date: 2026-12-20

"""
from alembic import op
import sqlalchemy as sa


revision = 'j49sitesettings01'
down_revision = 'i47postsends01'
branch_labels = None
depends_on = None


def upgrade():
    # Sin filas: mientras no se guarde nada, el blog usa los textos por defecto.
    op.create_table(
        'site_settings',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=80), nullable=True),
        sa.Column('description', sa.String(length=160), nullable=True),
        sa.Column('intro', sa.Text(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )


def downgrade():
    op.drop_table('site_settings')
