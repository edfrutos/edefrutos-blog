# Phase 15: Rate limit Redis - Context

**Gathered:** 2026-05-21
**Status:** Ready for planning (defaults del milestone — sin discuss interactivo)

<domain>
## Phase Boundary

Backend Redis opt-in para el decorador `@rate_limited` existente, compartiendo contadores entre workers Gunicorn cuando `REDIS_URL` está configurado. Sin Redis: comportamiento in-memory actual preservado. Alcance: `utils/rate_limit.py`, tests, documentación env. Sin cambios en `views/main.py` ni en la firma del decorador. Sin Sentry, sin hardening login (fase 16).

</domain>

<decisions>
## Implementation Decisions

### Selección de backend
- **D-01:** Leer `REDIS_URL` de entorno (mismo patrón opt-in que `SENTRY_DSN`). Vacío → backend in-memory.
- **D-02:** Init en `create_app()` vía `init_rate_limit_backend(app)` tras extensiones de observabilidad, antes de blueprints (permite override en tests vía env).
- **D-03:** Si `REDIS_URL` está definido pero la conexión Redis falla al init → log warning structlog y fallback a in-memory (INFRA-05b degradado).

### Algoritmo y API
- **D-04:** Mantener ventana deslizante (equivalente al deque actual), no ventana fija — paridad de comportamiento con producción actual.
- **D-05:** Clave por IP: `request.remote_addr or 'unknown'` — sin cambios.
- **D-06:** Decorador `@rate_limited(max_calls, period)` sin cambios de firma; solo POST limitado (igual que hoy).
- **D-07:** Scope global por IP entre usos del decorador (hoy solo `/contacto` — no introducir scope por ruta en v1.4).

### Redis
- **D-08:** Cliente `redis>=5.0` (redis-py). Prefijo de clave: `rate_limit:{ip}`.
- **D-09:** Implementación sliding window con sorted set: `ZREMRANGEBYSCORE` + `ZCARD` + `ZADD` + `EXPIRE`.
- **D-10:** Sin Redis obligatorio en dev ni en CI — tests de Redis usan `fakeredis`.

### Tests y conftest
- **D-11:** API pública `clear_rate_limits()` reemplaza acceso directo a `_rate_limit_storage` en conftest unit/integration/e2e.
- **D-12:** Tests unitarios existentes siguen sin HTTP; cubren memory backend.
- **D-13:** Tests nuevos con `fakeredis` demuestran límite compartido entre dos instancias de backend apuntando al mismo server fake (INFRA-05c).
- **D-14:** `fakeredis>=2.26` solo en bloque Testing de `requirements.txt`.

### Documentación
- **D-15:** `REDIS_URL` documentado en `.env.example` (comentado, placeholder local).
- **D-16:** Párrafo en README sección despliegue: Redis opt-in, fallback sin URL, contacto 3/h por IP.

### Claude's Discretion
- Split `rate_limit_backend.py` vs clases internas en `rate_limit.py` — preferir módulo dedicado si >80 LOC.
- Lazy import de `redis` solo cuando backend Redis activo.
- Pin exacto de versiones en requirements.

</decisions>

<canonical_refs>
## Canonical References

### Requirements & roadmap
- `.planning/REQUIREMENTS.md` — INFRA-05, INFRA-05b, INFRA-05c
- `.planning/ROADMAP.md` — Phase 15 success criteria

### Upstream
- `.planning/phases/14-monitorizacion-sentry/14-CONTEXT.md` — patrón opt-in env
- `utils/rate_limit.py` — implementación actual in-memory
- `views/main.py` — `@rate_limited(max_calls=3, period=3600)` en contacto
- `tests/unit/utils/test_rate_limit.py` — tests sin HTTP (mock time/request)
- `tests/integration/conftest.py`, `tests/e2e/conftest.py` — `clear_rate_limits` autouse

### Config & deploy
- `.env.example`, `README.md`, `config/config.py`

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- Decorador `rate_limited` con deque + `abort(429)` — refactorizar internals, no API.
- Fixture autouse `_clear_rate_limit_storage` en unit tests.
- `clear_rate_limits` en integration/e2e conftest.

### Established Patterns
- Opt-in env: Sentry (`utils/sentry_config.py`), mail, database URL.
- structlog para warnings de fallback Redis.
- Pyright strict en `utils/rate_limit.py`.

### Integration Points
- `app.py` — `init_rate_limit_backend(app)` en factory.
- Handler 429 existente en `app.py` — sin cambios.
- Conftest tres niveles deben usar `clear_rate_limits()` unificado.

</code_context>

<specifics>
## Specific Ideas

- Milestone v1.4 fijó: Redis y Sentry opt-in; dev local sin dependencias extra.
- Gunicorn 2 workers en Docker — rate limit in-memory hoy permite 6 POST/h por IP (3×workers); Redis corrige esto.

</specifics>

<deferred>
## Deferred Ideas

- Rate limit por ruta/endpoint key — solo contacto hoy
- X-Forwarded-For / proxy trust — backlog infra nginx
- Rate limit en otras rutas — fuera de scope

</deferred>

---

*Phase: 15-rate-limit-redis*
*Context gathered: 2026-05-21*
