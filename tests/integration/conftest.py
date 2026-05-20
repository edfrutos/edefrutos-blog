"""Fixtures de integración: CSRF activo, extracción de token y limpieza de rate limit."""

from __future__ import annotations

import re
from collections.abc import Generator

import pytest

from app import create_app
import utils.rate_limit as rl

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


@pytest.fixture(scope='function')
def csrf_app() -> Generator:
    """App Flask con CSRF habilitado (aislada por prueba)."""
    application = create_app('testing')
    application.config['WTF_CSRF_ENABLED'] = True
    yield application


@pytest.fixture(scope='function')
def csrf_client(csrf_app):
    """Cliente de pruebas con protección CSRF activa."""
    return csrf_app.test_client()


@pytest.fixture(autouse=True)
def clear_rate_limits():
    """Limpia el almacén global de rate limit entre pruebas de integración."""
    rl._rate_limit_storage.clear()
    yield
    rl._rate_limit_storage.clear()
