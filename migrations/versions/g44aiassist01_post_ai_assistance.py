"""posts.ai_assistance: entradas generadas o asistidas por IA

Revision ID: g44aiassist01
Revises: f20baseline001
Create Date: 2026-12-07

"""
from alembic import op
import sqlalchemy as sa


revision = 'g44aiassist01'
down_revision = 'f20baseline001'
branch_labels = None
depends_on = None


def upgrade():
    # Nullable y sin valor por defecto: las entradas existentes quedan como "sin IA".
    op.add_column('posts', sa.Column('ai_assistance', sa.String(length=20), nullable=True))


def downgrade():
    # batch_alter_table: SQLite no admite DROP COLUMN directo en todas las versiones.
    with op.batch_alter_table('posts') as batch_op:
        batch_op.drop_column('ai_assistance')
