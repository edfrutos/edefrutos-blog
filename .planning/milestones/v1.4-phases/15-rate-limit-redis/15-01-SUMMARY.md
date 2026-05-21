# 15-01 SUMMARY — Backends memory/Redis + init opt-in

**Completed:** 2026-05-21
**Status:** Done

## Entregables

- `redis>=5.0.0` en `requirements.txt`
- `utils/rate_limit_backend.py`: `MemoryRateLimitBackend`, `RedisRateLimitBackend`, `create_redis_backend`
- Refactor `utils/rate_limit.py`: `init_rate_limit_backend`, `clear_rate_limits`, `get_rate_limit_backend_name`
- `init_rate_limit_backend(app)` en `app.py` tras Sentry
- `utils/rate_limit_backend.py` en `strict[]` de pyrightconfig

## Verificación

- `pyright` → 0 errors
- `pytest tests/ -q` → 59 passed (incl. 3 memory unit tests)
- Sin `REDIS_URL`: backend `memory`

## Notas

- Redis unreachable → structlog warning + fallback memory
- Decorador `@rate_limited` sin cambios de firma; `views/main.py` intacto
