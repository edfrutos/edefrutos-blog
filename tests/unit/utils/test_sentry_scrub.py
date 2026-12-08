"""Sentry no recibe contraseñas ni credenciales de formularios (DEST-02)."""

from __future__ import annotations

from typing import Any

from utils.sentry_config import _before_send  # pyright: ignore[reportPrivateUsage]


def test_before_send_filters_secret_form_fields() -> None:
    event: dict[str, Any] = {'request': {'url': 'https://x/admin/destinations/new', 'data': {
        'name': 'Blog', 'app_password': 'secreto', 'password': 'p', 'csrf_token': 't',
    }}}
    result = _before_send(event, {})
    data = result['request']['data']
    assert data == {'name': 'Blog', 'app_password': '[Filtered]', 'password': '[Filtered]', 'csrf_token': '[Filtered]'}


def test_before_send_still_drops_health() -> None:
    assert _before_send({'request': {'url': 'https://x/health'}}, {}) is None
