# Phase 13: Logging estructurado - Context

**Gathered:** 2026-05-21
**Status:** Ready for planning

<domain>
## Phase Boundary

Unificar logging de la aplicación con structlog: logs JSON parseables en producción, console legible en desarrollo, y `request_id` en cada línea HTTP. Sustituir `current_app.logger` y alinear `app.py` con la infra existente en `utils/logging_config.py`. Sin Sentry (fase 14), sin Redis (fase 15).

</domain>

<decisions>
## Implementation Decisions

### API de logging unificada
- **D-01:** `structlog.get_logger(__name__)` en cada módulo de aplicación (views, utils). Decisión del usuario: "el que tú quieras" → patrón estándar structlog por módulo.
- **D-02:** Eventos con keyword args estructurados (`logger.error("image_optimize_failed", error=str(e), post_id=post.id)`) — no f-strings en mensajes de producción.
- **D-03:** Migrar los únicos sitios runtime actuales: `views/admin.py` (2 calls) y `utils/mail.py` (2 calls). No hay `current_app.logger` en auth.py hoy.

### Prod vs dev
- **D-04:** JSON renderer cuando `FLASK_ENV=production` (o config class `ProductionConfig`). Console renderer en development/testing.
- **D-05:** Actualizar `setup_logging()` para basarse en config class / `FLASK_ENV`, no solo `app.debug` — evita console logs en Gunicorn prod si DEBUG quedara mal configurado.
- **D-06:** Mantener `LOG_LEVEL` desde env (ya soportado). Default INFO en prod, DEBUG permitido en dev.

### request_id en HTTP
- **D-07:** Registrar middleware `RequestID` de `flask_log_request_id` en `create_app()` — hoy solo existe el filtro en `logging_config.py`, no el middleware.
- **D-08:** Cada línea de log HTTP debe incluir `request_id` vía `RequestIDLogFilter` ya configurado.
- **D-09:** Propagar header `X-Request-ID` en respuestas (comportamiento estándar de la librería) para correlación con reverse proxy.

### Alcance del cambio
- **D-10:** Invocar `setup_logging(app)` al inicio de `create_app()` en `app.py` (entry point real; `app_complex.py` ya lo hace pero no es el WSGI de prod).
- **D-11:** Añadir log estructurado en handler 500 (`app.py`) con contexto de request (path, method, request_id).
- **D-12:** **Fuera de alcance:** `print()` en bloque `if __name__ == '__main__'` (banner dev) y scripts CLI (`create_admin.py`). **Fuera de alcance:** `app_simple.py` / `app_complex.py` (entry points legacy).
- **D-13:** Pyright strict debe seguir en 0 errores; retorno de `setup_logging` tipado como `structlog.stdlib.BoundLogger` (fix conocido de v1.0 review).

### Claude's Discretion
- Añadir `bind_contextvars(user_id=...)` en requests autenticados (opcional, nice-to-have).
- Ajustes menores de processor chain structlog.
- Tests de logging: smoke unitario opcional si aporta valor; no bloquear fase por cobertura de logs.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Requirements & roadmap
- `.planning/REQUIREMENTS.md` — INFRA-03, INFRA-03b
- `.planning/ROADMAP.md` — Phase 13 success criteria

### Existing implementation
- `utils/logging_config.py` — structlog configure, RequestIDLogFilter, handlers
- `app.py` — create_app factory (target: wire setup_logging + RequestID middleware)
- `config/config.py` — DevelopmentConfig / ProductionConfig / TestingConfig (DEBUG, FLASK_ENV)
- `requirements.txt` — structlog, flask-log-request-id

### Conventions
- `.planning/codebase/CONVENTIONS.md` — logging patterns, docstrings en español
- `CLAUDE.md` — structlog en stack, LOG_LEVEL por entorno

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `utils/logging_config.py`: structlog processors, JSON/console switch, RequestIDLogFilter, Flask/root logger wiring — extend, don't rewrite.
- `flask-log-request-id` ya en requirements; solo falta middleware en `app.py`.

### Established Patterns
- `app_complex.py` muestra el patrón deseado: `setup_logging(app)` + `structlog.get_logger()` con eventos keyword (`logger.info("...", username="admin")`).
- Views usan flash para errores de usuario; logs son para operadores, no para UX.

### Integration Points
- `create_app()` en `app.py` — punto único para setup_logging + RequestID middleware.
- `views/admin.py` — errores de optimización de imagen (I/O).
- `utils/mail.py` — errores SMTP en cola background (threading); logger debe funcionar fuera de request context cuando aplique.

</code_context>

<specifics>
## Specific Ideas

- Usuario delegó elección de API a Claude → patrón estándar structlog por módulo.
- Usuario seleccionó las 4 áreas grises pero omitió preguntas de prod/dev → defaults recomendados (FLASK_ENV=production → JSON).

</specifics>

<deferred>
## Deferred Ideas

- Enriquecer logs con Sentry breadcrumbs — Phase 14
- Correlación Redis rate limit con request_id — Phase 15
- Logging en `app_simple.py` / `app_complex.py` — legacy, no entry point de prod

</deferred>

---

*Phase: 13-logging-estructurado*
*Context gathered: 2026-05-21*
