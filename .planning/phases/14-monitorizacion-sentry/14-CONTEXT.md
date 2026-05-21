# Phase 14: Monitorización Sentry - Context

**Gathered:** 2026-05-21
**Status:** Ready for planning

<domain>
## Phase Boundary

Integración opt-in de Sentry para capturar errores de producción cuando `SENTRY_DSN` está configurado. Sin DSN: cero imports ni overhead. Complementa structlog (Phase 13) — logs locales + alertas en Sentry. Sin performance tracing, sin Redis (fase 15), sin cambios en rate limit.

</domain>

<decisions>
## Implementation Decisions

### Cuándo activar Sentry
- **D-01:** Inicializar `sentry_sdk` solo si `SENTRY_DSN` está definido y no vacío. Sin DSN → no import lazy, no init, app idéntica a hoy.
- **D-02:** Init en `create_app()` tras `setup_logging(app)`, vía módulo dedicado `utils/sentry_config.py` (patrón simétrico a `logging_config.py`).
- **D-03:** Tests (`create_app('testing')`) no configuran DSN — Sentry inactivo en pytest.

### Contexto en eventos
- **D-04:** Tag `request_id` en cada evento usando `get_request_id()` de `utils/logging_config.py` (correlación logs ↔ Sentry).
- **D-05:** Si usuario autenticado (`flask_login.current_user`), setear Sentry user con `id` numérico solamente — sin email, username ni PII.
- **D-06:** No adjuntar bodies de formulario, cookies ni headers Authorization. Confiar en scrubbing default de sentry-sdk + no capturar request data extra.

### Errores vs performance
- **D-07:** Solo errores: `traces_sample_rate=0.0`, sin profiling. No APM ni transaction tracing en v1.4.
- **D-08:** Capturar explícitamente en handler 500 (`internal_error`) con `sentry_sdk.capture_exception()` — el handler traga la excepción y FlaskIntegration no la vería otherwise.
- **D-09:** Excepciones no capturadas fuera del handler 500 las captura FlaskIntegration automáticamente.

### Variables y release
- **D-10:** Variables documentadas en `.env.example`:
  - `SENTRY_DSN` (opcional)
  - `SENTRY_ENVIRONMENT` (opcional; default `FLASK_ENV` o `production`/`development`)
- **D-11:** `release` = `APP_VERSION` de config (`2.0.0` hoy).
- **D-12:** Documentar en README sección deploy (junto a Gmail/health): cómo crear proyecto Sentry, DSN, y verificar con error de prueba opcional.

### Claude's Discretion
- Versión pin de `sentry-sdk[flask]` en requirements.txt.
- `before_send` hook para filtrar eventos de health checks (`/health`, `/metrics`) si generan ruido.
- Test unitario con mock de `sentry_sdk.init` (opcional, no bloqueante).

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Requirements & roadmap
- `.planning/REQUIREMENTS.md` — INFRA-04, INFRA-04b
- `.planning/ROADMAP.md` — Phase 14 success criteria

### Upstream (Phase 13)
- `.planning/phases/13-logging-estructurado/13-CONTEXT.md`
- `.planning/phases/13-logging-estructurado/13-01-SUMMARY.md`
- `utils/logging_config.py` — `get_request_id()`, structlog setup
- `app.py` — handler 500 con structlog, `create_app()` factory

### Config & deploy
- `config/config.py` — `APP_VERSION`, `ProductionConfig`
- `.env.example` — plantilla env vars
- `DEPLOY.md` o README deploy section — destino documentación

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `get_request_id()` — tag Sentry sin reimplementar request id.
- `logger.error("internal_server_error", ...)` en handler 500 — añadir `capture_exception` al mismo punto.
- Patrón opt-in env: igual que `SENTRY_DSN` / futuro `REDIS_URL`.

### Established Patterns
- Factory `create_app()` con extensiones tras config load.
- structlog keyword events — Sentry no reemplaza logs locales.

### Integration Points
- Nuevo `utils/sentry_config.py` con `init_sentry(app: Flask) -> None`.
- Llamada desde `app.py` entre `setup_logging` y `init_db`.
- Handler 500 en `app.py` — capture condicional si sentry inicializado.

</code_context>

<specifics>
## Specific Ideas

- Usuario delegó todas las áreas a Claude → defaults recomendados del milestone (opt-in DSN, errors-only, request_id correlation).
- Phase 13 dejó explícito: Sentry breadcrumbs enriquecidos — ahora es el scope de esta fase.

</specifics>

<deferred>
## Deferred Ideas

- Performance traces / profiling — backlog post-v1.4
- Sentry en CI/pytest — innecesario
- Redis rate limit correlation — Phase 15

</deferred>

---

*Phase: 14-monitorizacion-sentry*
*Context gathered: 2026-05-21*
