"""Nombre, descripción y presentación del blog: lectura, validación y guardado."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

import structlog
from sqlalchemy.exc import SQLAlchemyError

from models import db
from models.site_settings import SITE_SETTINGS_ID, SiteSettings

logger = structlog.get_logger(__name__)

SITE_NAME_MAX = 80
SITE_DESCRIPTION_MAX = 160
SITE_INTRO_MAX = 1000


@dataclass(frozen=True)
class SiteIdentity:
    """Textos del blog; una cadena vacía significa «usar el valor por defecto»."""

    name: str = ''
    description: str = ''
    intro: str = ''


def get_site_identity() -> SiteIdentity:
    """Textos guardados. Si la BD falla devuelve los vacíos: lo usan también las páginas de error."""
    try:
        row = db.session.get(SiteSettings, SITE_SETTINGS_ID)
    except SQLAlchemyError as exc:
        db.session.rollback()
        logger.warning('site_settings_unavailable', error=type(exc).__name__)
        return SiteIdentity()
    if row is None:
        return SiteIdentity()
    return SiteIdentity(
        name=row.name or '', description=row.description or '', intro=row.intro or ''
    )


def site_intro() -> str:
    """Presentación que se muestra al principio del listado ('' si no hay)."""
    return get_site_identity().intro


def parse_site_settings_form(form: Mapping[str, str]) -> SiteIdentity | list[str]:
    """Valida el formulario; devuelve los textos o la lista de errores."""
    name = ' '.join(form.get('name', '').split())
    description = ' '.join(form.get('description', '').split())
    intro = form.get('intro', '').replace('\r\n', '\n').strip()

    errors: list[str] = []
    if len(name) > SITE_NAME_MAX:
        errors.append(f'El nombre no puede superar {SITE_NAME_MAX} caracteres.')
    if len(description) > SITE_DESCRIPTION_MAX:
        errors.append(f'La descripción no puede superar {SITE_DESCRIPTION_MAX} caracteres.')
    if len(intro) > SITE_INTRO_MAX:
        errors.append(f'La presentación no puede superar {SITE_INTRO_MAX} caracteres.')
    if errors:
        return errors
    return SiteIdentity(name=name, description=description, intro=intro)


def save_site_identity(identity: SiteIdentity) -> None:
    """Guarda los textos en la fila única; los vacíos vuelven al valor por defecto."""
    row = db.session.get(SiteSettings, SITE_SETTINGS_ID)
    if row is None:
        row = SiteSettings()
        row.id = SITE_SETTINGS_ID
        db.session.add(row)
    row.name = identity.name or None
    row.description = identity.description or None
    row.intro = identity.intro or None
    db.session.commit()
