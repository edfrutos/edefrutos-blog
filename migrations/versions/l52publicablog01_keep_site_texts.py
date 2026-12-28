"""site_settings: conserva el nombre y la descripción de los blogs ya instalados

La aplicación pasa a llamarse PublicaBlog y con ella los textos por defecto. Los blogs que
usaban los anteriores sin haberlos guardado cambiarían de nombre al actualizar.

Revision ID: l52publicablog01
Revises: k51sendsync01
Create Date: 2026-12-28

"""
from datetime import datetime, timezone

from alembic import op
import sqlalchemy as sa


revision = 'l52publicablog01'
down_revision = 'k51sendsync01'
branch_labels = None
depends_on = None

OLD_NAME = 'EdeFrutos Blog'
OLD_DESCRIPTION = 'Artículos, tutoriales y notas sobre desarrollo, sistemas y tecnología.'

users = sa.table('users', sa.column('id', sa.Integer))
settings = sa.table(
    'site_settings',
    sa.column('id', sa.Integer),
    sa.column('name', sa.String),
    sa.column('description', sa.String),
    sa.column('updated_at', sa.DateTime),
)


def upgrade():
    conn = op.get_bind()
    # Sin usuarios es una instalación nueva: se queda con los textos de PublicaBlog.
    if conn.execute(sa.select(users.c.id).limit(1)).first() is None:
        return
    if conn.execute(sa.select(settings.c.id).where(settings.c.id == 1)).first() is None:
        conn.execute(settings.insert().values(
            id=1, name=OLD_NAME, description=OLD_DESCRIPTION, updated_at=datetime.now(timezone.utc),
        ))
        return
    for column, old in ((settings.c.name, OLD_NAME), (settings.c.description, OLD_DESCRIPTION)):
        conn.execute(
            settings.update()
            .where(settings.c.id == 1, sa.or_(column.is_(None), column == ''))
            .values({column.name: old})
        )


def downgrade():
    # Los textos guardados coinciden con los valores por defecto anteriores: no hay nada que deshacer.
    pass
