"""Integración opt-in de Sentry para captura de errores en producción."""
from __future__ import annotations

import os
from typing import Any, cast

from flask import Flask

_sentry_enabled = False

_NOISY_PATH_SUFFIXES = ('/health', '/health/email', '/metrics')

# Campos de formulario que nunca deben llegar a Sentry (contraseñas y credenciales)
_SECRET_FIELDS = frozenset({'password', 'password2', 'app_password', 'csrf_token'})
_FILTERED = '[Filtered]'


def is_sentry_enabled() -> bool:
    """Indica si Sentry se inicializó en este proceso."""
    return _sentry_enabled


def _before_send(event: Any, hint: Any) -> Any:
    if not isinstance(event, dict):
        return event
    ev = cast(dict[str, Any], event)
    request_info = ev.get('request')
    if not isinstance(request_info, dict):
        return cast(Any, event)
    req = cast(dict[str, Any], request_info)
    url = cast(str | None, req.get('url'))
    if isinstance(url, str):
        for suffix in _NOISY_PATH_SUFFIXES:
            if url.endswith(suffix):
                return None
    data = req.get('data')
    if isinstance(data, dict):
        form = cast(dict[str, Any], data)
        for key in _SECRET_FIELDS.intersection(form):
            form[key] = _FILTERED
    return cast(Any, event)


def init_sentry(app: Flask) -> None:
    """Inicializa Sentry solo si SENTRY_DSN está configurado."""
    global _sentry_enabled

    dsn = os.environ.get('SENTRY_DSN', '').strip()
    if not dsn:
        return

    import sentry_sdk
    from sentry_sdk.integrations.flask import FlaskIntegration

    cfg = cast(dict[str, Any], app.config)
    environment = os.environ.get('SENTRY_ENVIRONMENT') or os.environ.get('FLASK_ENV', 'development')
    release = str(cfg.get('APP_VERSION', 'unknown'))

    sentry_sdk.init(
        dsn=dsn,
        environment=environment,
        release=release,
        traces_sample_rate=0.0,
        integrations=[FlaskIntegration()],
        before_send=_before_send,
    )
    _sentry_enabled = True


def capture_error(error: BaseException) -> None:
    """Envía una excepción a Sentry si la integración está activa."""
    if not _sentry_enabled:
        return
    import sentry_sdk

    sentry_sdk.capture_exception(error)


def bind_sentry_request_context() -> None:
    """Tags de correlación por request; no-op si Sentry inactivo."""
    if not _sentry_enabled:
        return
    import sentry_sdk
    from flask_login import current_user

    from utils.logging_config import get_request_id

    request_id = get_request_id()
    if request_id:
        sentry_sdk.set_tag('request_id', request_id)
    try:
        if current_user.is_authenticated:
            sentry_sdk.set_user({'id': str(current_user.id)})
        else:
            sentry_sdk.set_user(None)
    except Exception:
        pass
