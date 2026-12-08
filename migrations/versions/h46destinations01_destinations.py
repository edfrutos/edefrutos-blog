"""destinations: sitios WordPress a los que enviar contenido

Revision ID: h46destinations01
Revises: g44aiassist01
Create Date: 2026-12-08

"""
from alembic import op
import sqlalchemy as sa


revision = 'h46destinations01'
down_revision = 'g44aiassist01'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'destinations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('base_url', sa.String(length=255), nullable=False),
        sa.Column('kind', sa.String(length=20), nullable=False),
        sa.Column('username', sa.String(length=100), nullable=False),
        sa.Column('credential_encrypted', sa.Text(), nullable=False),
        sa.Column('default_status', sa.String(length=20), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('ai_provider', sa.String(length=20), nullable=True),
        sa.Column('ai_model', sa.String(length=100), nullable=True),
        sa.Column('last_check_at', sa.DateTime(), nullable=True),
        sa.Column('last_check_code', sa.String(length=30), nullable=True),
        sa.Column('last_check_message', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
    )


def downgrade():
    op.drop_table('destinations')
