---
type: quick
slug: logs-info-tras-migraciones
created: 2026-12-17
origin: incidencia #1 de .planning/v2.2-UAT.md
---

# Quick: los logs INFO sobreviven a las migraciones del arranque

## Problema

`create_app()` llama a `setup_logging()` y después a `upgrade()`. `migrations/env.py`
ejecuta `fileConfig(alembic.ini)`, que deja la raíz en WARN con su propio handler:
todos los eventos INFO de structlog (`ai.call` correcto, `ai_draft_saved`, envíos…)
se pierden en desarrollo y en Gunicorn. Solo salen los WARNING.

## Cambios

- `setup_logging()` marca `app.extensions['app_logging']`; `env.py` solo aplica
  `fileConfig` cuando la app no ha configurado los logs (Alembic suelto o tests
  que llaman a `upgrade()` sin `create_app()`).
- `setup_logging()` mantiene `werkzeug` en INFO ("Running on" y log de peticiones,
  que antes solo devolvía `alembic.ini`) y `sqlalchemy.engine` en WARN (sin SQL en el log).

## Verificación

Test de integración: `setup_logging()` + `upgrade()` → un evento INFO de structlog
llega al handler de la app y werkzeug sigue en INFO. Suite completa, Pyright y
arranque real de `flask run` (ver "Running on" y `ai.call` con la API real).
