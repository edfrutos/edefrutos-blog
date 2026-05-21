# 14-01 SUMMARY — Sentry infra opt-in

**Completed:** 2026-05-21
**Status:** Done

## Entregables

- `sentry-sdk[flask]>=2.19.0` en `requirements.txt`
- `utils/sentry_config.py`: `init_sentry`, `is_sentry_enabled`, `capture_error`, `_before_send` filtrando `/health`, `/health/email`, `/metrics`
- `init_sentry(app)` en `app.py` tras `setup_logging`, antes de `RequestID`
- `utils/sentry_config.py` en array `strict` de `pyrightconfig.json`

## Verificación

- `pyright` → 0 errors
- `is_sentry_enabled()` → False sin `SENTRY_DSN`
- `pytest tests/ -q` → 56 passed

## Notas

- Init solo si `SENTRY_DSN` no vacío; `traces_sample_rate=0.0`
- `release=APP_VERSION`, `environment` desde `SENTRY_ENVIRONMENT` o `FLASK_ENV`
