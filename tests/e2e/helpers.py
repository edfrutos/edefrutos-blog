"""Utilidades E2E — extracción de tokens CSRF desde HTML."""

from __future__ import annotations

import re

_CSRF_INPUT_RE = re.compile(
    r'<input[^>]+name=["\']csrf_token["\'][^>]+value=["\']([^"\']+)["\']',
    re.IGNORECASE,
)
_CSRF_INPUT_RE_ALT = re.compile(
    r'<input[^>]+value=["\']([^"\']+)["\'][^>]+name=["\']csrf_token["\']',
    re.IGNORECASE,
)


def extract_csrf_token(html: str) -> str:
    """Extrae el valor de csrf_token del HTML de un formulario."""
    for pattern in (_CSRF_INPUT_RE, _CSRF_INPUT_RE_ALT):
        match = pattern.search(html)
        if match:
            return match.group(1)
    raise AssertionError('No se encontró csrf_token en el HTML del formulario')
