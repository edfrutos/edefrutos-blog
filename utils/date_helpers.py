"""Fechas en español para las plantillas.

``strftime('%B')`` depende del locale del proceso (en Docker, inglés), así que los
nombres de los meses se escriben aquí.

La base de datos guarda las horas en UTC; aquí se pasan a la zona del blog (``SITE_TIMEZONE``).
"""

from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any, cast
from zoneinfo import ZoneInfo

from flask import current_app, has_app_context

DEFAULT_TIMEZONE = 'Europe/Madrid'

_MONTHS = (
    'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
    'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre',
)
_MONTHS_SHORT = ('ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sept', 'oct', 'nov', 'dic')


def site_timezone() -> ZoneInfo:
    """Zona horaria del blog; la de Madrid si ``SITE_TIMEZONE`` está vacía o no existe."""
    name = DEFAULT_TIMEZONE
    if has_app_context():
        cfg = cast(dict[str, Any], current_app.config)
        name = str(cfg.get('SITE_TIMEZONE') or DEFAULT_TIMEZONE)
    try:
        return ZoneInfo(name)
    except (KeyError, ValueError, OSError):
        return ZoneInfo(DEFAULT_TIMEZONE)


def to_local(value: datetime) -> datetime:
    """Pasa a la hora del blog; sin zona se entiende UTC, como en la base de datos."""
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(site_timezone())


def _local_day(value: date) -> date:
    return to_local(value) if isinstance(value, datetime) else value


def numeric_date(value: datetime | None) -> str:
    """«05/12/2026» en la hora del blog; cadena vacía si no hay fecha."""
    return to_local(value).strftime('%d/%m/%Y') if value else ''


def numeric_datetime(value: datetime | None) -> str:
    """«05/12/2026 11:30» en la hora del blog; cadena vacía si no hay fecha."""
    return to_local(value).strftime('%d/%m/%Y %H:%M') if value else ''


def long_datetime(value: datetime | None) -> str:
    """«5 de diciembre de 2026 a las 11:30» en la hora del blog; cadena vacía si no hay fecha."""
    return f"{long_date(value)} a las {to_local(value).strftime('%H:%M')}" if value else ''


def input_datetime(value: datetime | None) -> str:
    """«2026-12-05T11:30», el formato de ``<input type="datetime-local">``."""
    return to_local(value).strftime('%Y-%m-%dT%H:%M') if value else ''


def long_date(value: date | None) -> str:
    """«5 de diciembre de 2026»; cadena vacía si no hay fecha."""
    value = _local_day(value) if value else None
    return f'{value.day} de {_MONTHS[value.month - 1]} de {value.year}' if value else ''


def short_date(value: date | None) -> str:
    """«5 dic 2026»; cadena vacía si no hay fecha."""
    value = _local_day(value) if value else None
    return f'{value.day} {_MONTHS_SHORT[value.month - 1]} {value.year}' if value else ''


def month_year(value: date | None) -> str:
    """«diciembre de 2026»; cadena vacía si no hay fecha."""
    value = _local_day(value) if value else None
    return f'{_MONTHS[value.month - 1]} de {value.year}' if value else ''
