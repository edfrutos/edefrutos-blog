"""Rate limiting por IP para rutas públicas (memory o Redis opt-in)."""
from __future__ import annotations

import os
import time
from functools import wraps  # noqa: F401 — used by decorator
from typing import Any, Callable, TypeVar, cast

import structlog
from flask import Flask, abort, request

from utils.rate_limit_backend import MemoryRateLimitBackend, RateLimitBackend, create_redis_backend

F = TypeVar('F', bound=Callable[..., Any])

logger = structlog.get_logger(__name__)

_backend: RateLimitBackend = MemoryRateLimitBackend()
_backend_name: str = 'memory'


def init_rate_limit_backend(app: Flask) -> None:
    """Selecciona backend memory o Redis según REDIS_URL."""
    global _backend, _backend_name

    _ = app  # reservado para override futuro vía app.config
    url = os.environ.get('REDIS_URL', '').strip()
    if not url:
        _backend = MemoryRateLimitBackend()
        _backend_name = 'memory'
        return

    redis_backend = create_redis_backend(url)
    if redis_backend is not None:
        _backend = redis_backend
        _backend_name = 'redis'
        logger.info('rate_limit_backend_selected', backend='redis')
        return

    logger.warning('rate_limit_redis_unavailable', fallback='memory')
    _backend = MemoryRateLimitBackend()
    _backend_name = 'memory'


def clear_rate_limits() -> None:
    """Limpia contadores del backend activo (tests)."""
    _backend.clear()


def get_rate_limit_backend_name() -> str:
    """Nombre del backend activo: 'memory' o 'redis'."""
    return _backend_name


def rate_limited(max_calls: int = 3, period: int = 3600) -> Callable[[F], F]:
    """Limita peticiones por IP; exceder el máximo devuelve HTTP 429."""

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            if request.method != 'POST':
                return func(*args, **kwargs)

            client_ip = request.remote_addr or 'unknown'
            now = time.time()
            if not _backend.check_and_record(client_ip, max_calls, period, now):
                abort(429)

            return func(*args, **kwargs)

        return cast(F, wrapper)

    return decorator
