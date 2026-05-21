# 13-01 SUMMARY — Logging infra (setup + request_id)

**Completed:** 2026-05-21
**Status:** Done

## Entregables

- `setup_logging(app)` + `RequestID(app)` en `app.py`
- `utils/logging_config.py`: renderer JSON si `FLASK_ENV=production`, console en entorno local
- `SafeRequestIDLogFilter` + `get_request_id()` — compatible Flask 3 (evita `_app_ctx_stack` roto en flask-log-request-id 0.10.1)
- Header `X-Request-ID` en respuestas HTTP
- Stub Pyright: `typings/flask_log_request_id/__init__.pyi` ampliado con `RequestID`

## Verificación

- `pyright` → 0 errors
- `pytest tests/ -q` → 56 passed

## Notas

- `RequestIDLogFilter` de la librería no es seguro con Flask 3; filtro propio lee `g.log_request_id`.
