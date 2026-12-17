---
type: quick
slug: logs-info-tras-migraciones
status: complete
completed: 2026-12-17
---

# Resumen

- `setup_logging()` marca `app.extensions['app_logging']` (`LOGGING_CONFIGURED`); `migrations/env.py` solo aplica `fileConfig(alembic.ini)` si la app no configuró los logs.
- `setup_logging()` deja `werkzeug` en INFO y `sqlalchemy.engine` en WARN (antes dependían de `alembic.ini`).
- Test nuevo `test_upgrade_after_setup_logging_keeps_info_events` (fallaba antes del cambio). 555 passed; Pyright estricto 0 errores en `utils/logging_config.py`.
- Verificado con la API real: `ai.call` (modelo, tokens, duración, `request_id`, `provider_request_id`) y `ai_draft_saved` salen en el log, sin clave, sin contenido y sin SQL. `flask run` sigue mostrando "Running on" y el log de peticiones.
