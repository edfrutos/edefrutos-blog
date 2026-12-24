"""Fechas en español para las plantillas.

``strftime('%B')`` depende del locale del proceso (en Docker, inglés), así que los
nombres de los meses se escriben aquí.
"""

from __future__ import annotations

from datetime import date

_MONTHS = (
    'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
    'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre',
)
_MONTHS_SHORT = ('ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sept', 'oct', 'nov', 'dic')


def long_date(value: date | None) -> str:
    """«5 de diciembre de 2026»; cadena vacía si no hay fecha."""
    return f'{value.day} de {_MONTHS[value.month - 1]} de {value.year}' if value else ''


def short_date(value: date | None) -> str:
    """«5 dic 2026»; cadena vacía si no hay fecha."""
    return f'{value.day} {_MONTHS_SHORT[value.month - 1]} {value.year}' if value else ''


def month_year(value: date | None) -> str:
    """«diciembre de 2026»; cadena vacía si no hay fecha."""
    return f'{_MONTHS[value.month - 1]} de {value.year}' if value else ''
