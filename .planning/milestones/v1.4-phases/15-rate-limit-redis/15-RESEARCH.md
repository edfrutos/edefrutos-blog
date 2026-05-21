# Phase 15 Research — Rate limit Redis

**Researched:** 2026-05-21
**Scope:** INFRA-05 / 05b / 05c

## Problem

Gunicorn corre 2 workers (`Dockerfile`). `_rate_limit_storage` es dict module-level **por proceso** → límite efectivo `max_calls × workers` (6 POST/h en contacto con max=3).

## Target behavior

| Env | Backend | Workers share limit |
|-----|---------|---------------------|
| Sin `REDIS_URL` | In-memory deque | No (status quo) |
| Con `REDIS_URL` | Redis sorted set | Sí |
| Redis URL pero down | In-memory + warning log | No (degraded) |

## Algorithm parity (sliding window)

Implementación actual (`utils/rate_limit.py`):

1. Purge timestamps `<= now - period`
2. Si `len(calls) >= max_calls` → 429
3. Append `now`

Equivalente Redis (sorted set, score = timestamp):

```
ZREMRANGEBYSCORE key 0 (now - period)
count = ZCARD key
if count >= max_calls: reject
ZADD key {unique_member: now}
EXPIRE key period
```

Miembro único evita colisión en mismo segundo (`f"{now}:{uuid4().hex[:8]}"`).

## Dependencies

| Package | Use |
|---------|-----|
| `redis>=5.0.0` | Cliente producción |
| `fakeredis>=2.26.0` | Tests CI sin servidor Redis |

Lazy import `redis` cuando backend Redis seleccionado — sin URL no importar.

## Test strategy

1. **Memory (existing):** mock `time` + `request` — actualizar fixture a `clear_rate_limits()`.
2. **Redis unit:** `FakeRedis(server=FakeServer())` — dos backends mismo server → 3ª llamada bloqueada tras 2 en backend A.
3. **Regression:** `pyright`, pytest 56+ nuevos, E2E sin cambios de flujo (conftest clear actualizado).

## API surface (stable)

```python
def init_rate_limit_backend(app: Flask) -> None: ...
def clear_rate_limits() -> None: ...
def rate_limited(max_calls: int = 3, period: int = 3600) -> Callable[[F], F]: ...  # unchanged
def get_backend_name() -> str: ...  # optional, for tests: 'memory' | 'redis'
```

## Risks

| Risk | Mitigation |
|------|------------|
| Redis latency on every POST | Solo contacto; 1 pipeline Redis por request |
| CI needs Redis daemon | fakeredis, no service |
| Tests break on `_rate_limit_storage` removal | Public `clear_rate_limits()` + keep memory storage internal |
| git-secrets on REDIS_URL examples | Placeholder `redis://localhost:6379/0` comentado |

## References

- `utils/rate_limit.py` — current deque impl
- `.planning/milestones/v1.1-phases/05-cobertura-unitaria/05-RESEARCH.md` — mock patterns
- `.planning/milestones/v1.1-phases/06-integracion-y-ci/06-RESEARCH.md` — clear_rate_limits pattern
