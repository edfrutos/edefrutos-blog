"""Helpers para construir URLs absolutas del sitio (meta tags, crawlers)."""
from __future__ import annotations

from typing import Any, cast

from flask import current_app


def normalize_site_url(site_url: str) -> str:
    """Elimina espacios y barra final de la URL base del sitio."""
    return site_url.strip().rstrip('/')


def absolute_url(path: str) -> str:
    """Combina SITE_URL con un path relativo; paths ya absolutos se devuelven tal cual."""
    cleaned = path.strip()
    if cleaned.startswith(('http://', 'https://')):
        return cleaned
    base = normalize_site_url(
        str(cast(dict[str, Any], current_app.config).get('SITE_URL', ''))
    )
    if not base:
        base = 'http://localhost:5003'
    if not cleaned:
        return base
    if not cleaned.startswith('/'):
        cleaned = f'/{cleaned}'
    return f'{base}{cleaned}'
