"""Rate limiting en memoria por IP para rutas públicas."""
import time
from collections import defaultdict, deque
from functools import wraps  # noqa: F401 — used by decorator
from typing import Any, Callable, TypeVar

from flask import abort, request

F = TypeVar('F', bound=Callable[..., Any])

_rate_limit_storage: dict[str, deque[float]] = defaultdict(deque)


def rate_limited(max_calls: int = 3, period: int = 3600) -> Callable[[F], F]:
    """Limita peticiones por IP; exceder el máximo devuelve HTTP 429."""

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            if request.method != 'POST':
                return func(*args, **kwargs)

            client_ip = request.remote_addr or 'unknown'
            now = time.time()
            calls = _rate_limit_storage[client_ip]

            while calls and calls[0] <= now - period:
                calls.popleft()

            if len(calls) >= max_calls:
                abort(429)

            calls.append(now)
            return func(*args, **kwargs)

        return wrapper  # type: ignore[return-value]

    return decorator
