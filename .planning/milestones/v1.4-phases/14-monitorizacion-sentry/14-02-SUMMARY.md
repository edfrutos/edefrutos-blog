# 14-02 SUMMARY — Sentry context + capture 500 + docs

**Completed:** 2026-05-21
**Status:** Done

## Entregables

- `bind_sentry_request_context()` + `@app.before_request` — tag `request_id`, user `id` si autenticado (sin PII)
- `capture_error()` en handler 500 de `app.py`
- Documentación en `.env.example` y README (sección despliegue)

## Verificación

- `pyright` → 0 errors
- `pytest tests/ -q` → 56 passed
- Sin DSN: integración inactiva, cero overhead en runtime

## Notas

- `capture_exception` explícito necesario: FlaskIntegration no ve excepciones tragadas en handler 500
