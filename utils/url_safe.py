"""Validación de destinos de redirect post-login."""
from __future__ import annotations

from urllib.parse import urlparse


def is_safe_redirect_target(target: str | None) -> str | None:
    """Retorna el path interno seguro o None si el destino no es válido."""
    if target is None:
        return None
    cleaned = target.strip()
    if not cleaned:
        return None
    if not cleaned.startswith('/') or cleaned.startswith('//'):
        return None
    if '\\' in cleaned:
        return None
    parsed = urlparse(cleaned)
    if parsed.scheme or parsed.netloc:
        return None
    return cleaned
