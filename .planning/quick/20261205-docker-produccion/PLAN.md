---
type: quick
slug: docker-produccion
created: 2026-12-05
origin: /code-review 7c02351...HEAD (pendiente tras seed-admin-entorno-explicito)
---

# Quick: imagen Docker en modo producción

## Decisión (usuario, 2026-12-05)

El contenedor se sirve detrás de un proxy HTTPS, así que se añade
`ENV FLASK_ENV=production` al `Dockerfile`.

## Hallazgos durante la verificación (ya existían antes)

1. La imagen no arrancaba: `.dockerignore` excluye `instance/`, `/app` es de
   root y `appuser` no puede crear `/app/instance`
   (`PermissionError`, «Worker failed to boot»).
2. `migrations/env.py` llama a `fileConfig()` con `disable_existing_loggers=True`
   (valor por defecto). Como `create_app()` ejecuta `upgrade()` al arrancar, el
   logger `app` quedaba desactivado y sus avisos no aparecían en el log
   (p. ej. `admin_seed_skipped`).

## Cambios

1. `migrations/env.py`: `fileConfig(..., disable_existing_loggers=False)`.
2. `Dockerfile`: `ENV FLASK_ENV=production` y `/app/instance` con dueño `appuser`.
3. `Flask Blog CMS.md`: `-e FLASK_ENV=development` para Docker en local por HTTP,
   `ADMIN_SEED_PASSWORD` y `docker exec ... create_admin.py`, y tabla de variables.

## Verificación

- `docker build` y `docker run`: `/health` 200, `FLASK_ENV=production`, sin
  admin, cookie `Secure; HttpOnly` y aviso `admin_seed_skipped` visible en
  `docker logs`.
- `pytest tests` sin regresiones.
