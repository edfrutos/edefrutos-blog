"""Backends intercambiables para rate limiting por IP."""
from __future__ import annotations

import threading
import uuid
from abc import ABC, abstractmethod
from collections import defaultdict, deque
from typing import Any, cast


class RateLimitBackend(ABC):
    """Contrato para contadores de rate limit."""

    @abstractmethod
    def check_and_record(self, key: str, max_calls: int, period: int, now: float) -> bool:
        """Retorna True si la llamada está permitida; False si excede límite."""

    @abstractmethod
    def clear(self) -> None:
        """Resetea contadores (tests)."""


class MemoryRateLimitBackend(RateLimitBackend):
    """Ventana deslizante in-memory (un proceso).

    Con un lock: Gunicorn gthread atiende varias peticiones a la vez en el mismo
    proceso y comprobar + registrar debe ser atómico.
    """

    def __init__(self) -> None:
        self._storage: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def check_and_record(self, key: str, max_calls: int, period: int, now: float) -> bool:
        with self._lock:
            calls = self._storage[key]
            while calls and calls[0] <= now - period:
                calls.popleft()
            if len(calls) >= max_calls:
                return False
            calls.append(now)
            return True

    def clear(self) -> None:
        with self._lock:
            self._storage.clear()


class RedisRateLimitBackend(RateLimitBackend):
    """Ventana deslizante compartida vía sorted set Redis."""

    def __init__(self, redis_client: Any, key_prefix: str = 'rate_limit:') -> None:
        self._redis = redis_client
        self._key_prefix = key_prefix

    def _redis_key(self, key: str) -> str:
        return f'{self._key_prefix}{key}'

    def check_and_record(self, key: str, max_calls: int, period: int, now: float) -> bool:
        redis_key = self._redis_key(key)
        min_score = now - period
        pipe = self._redis.pipeline()
        pipe.zremrangebyscore(redis_key, 0, min_score)
        pipe.zcard(redis_key)
        results = pipe.execute()
        count = cast(int, results[1])
        if count >= max_calls:
            return False
        member = f'{now}:{uuid.uuid4().hex[:8]}'
        self._redis.zadd(redis_key, {member: now})
        self._redis.expire(redis_key, period)
        return True

    def clear(self) -> None:
        for key in self._redis.scan_iter(match=f'{self._key_prefix}*'):
            self._redis.delete(key)


def create_redis_backend(url: str) -> RedisRateLimitBackend | None:
    """Conecta a Redis; retorna None si la URL es inválida o el ping falla."""
    try:
        import redis

        client = cast(Any, redis.from_url(url, decode_responses=False))
        client.ping()
        return RedisRateLimitBackend(client)
    except Exception:
        return None
