"""Integración con Flask: clave de cifrado y cliente HTTP de los destinos."""

from __future__ import annotations

from typing import Any, cast

import structlog
from flask import Flask, current_app

from utils.destinations.crypto import CipherStatus, load_cipher
from utils.destinations.http import DEFAULT_TIMEOUT, HttpClient, PinnedHttpClient

_CIPHER_KEY = 'destination_cipher'
_HTTP_KEY = 'destination_http'


def _timeout(raw: object) -> float:
    try:
        value = float(str(raw)) if raw is not None else DEFAULT_TIMEOUT
    except ValueError:
        return DEFAULT_TIMEOUT
    return value if 0 < value <= 30 else DEFAULT_TIMEOUT


def init_destinations(app: Flask) -> CipherStatus:
    """Carga DESTINATION_SECRET_KEY y el cliente HTTP. Nunca impide arrancar."""
    config = cast(dict[str, Any], app.config)
    status = load_cipher(config.get('DESTINATION_SECRET_KEY'))
    app.extensions[_CIPHER_KEY] = status
    app.extensions[_HTTP_KEY] = PinnedHttpClient(timeout=_timeout(config.get('DESTINATION_HTTP_TIMEOUT')))
    if status.disabled_reason is not None:
        log: structlog.stdlib.BoundLogger = structlog.get_logger('destinations')
        log.info('destinations.disabled', reason=status.disabled_reason)
    return status


def get_cipher_status() -> CipherStatus:
    status = current_app.extensions.get(_CIPHER_KEY)
    if status is None:
        return CipherStatus(None, 'missing_key')
    return cast(CipherStatus, status)


def get_http_client() -> HttpClient:
    """Cliente saliente de la app (los tests lo sustituyen por uno simulado)."""
    client = current_app.extensions.get(_HTTP_KEY)
    if client is None:
        return PinnedHttpClient()
    return cast(HttpClient, client)


def set_http_client(app: Flask, client: HttpClient) -> None:
    app.extensions[_HTTP_KEY] = client


def destinations_status(status: CipherStatus) -> dict[str, object]:
    """Estado para /health (sin exponer la clave)."""
    return {'configured': status.disabled_reason is None, 'reason': status.disabled_reason}
