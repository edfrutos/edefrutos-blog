---
type: quick
slug: docker-produccion
status: complete
completed: 2026-12-05
---

# Resumen: imagen Docker en modo producción

## Hecho

- `migrations/env.py`: Alembic ya no desactiva los loggers de la app al
  ejecutar migraciones. Antes, el logger `app` quedaba desactivado en cada
  proceso que arrancaba.
- `Dockerfile`: `ENV FLASK_ENV=production` y `/app/instance` con dueño
  `appuser`. Antes la imagen no arrancaba.
- `Flask Blog CMS.md`: ejemplos `docker run` actualizados (desarrollo por HTTP
  con `FLASK_ENV=development`, `ADMIN_SEED_PASSWORD` y `create_admin.py` con
  `docker exec`) y tabla de variables.

## Verificación

- Contenedor real: `/health` 200, `FLASK_ENV=production`, sin admin, cookie de
  sesión `Secure; HttpOnly; SameSite=Lax`, `admin_seed_skipped` visible y
  ninguna contraseña en los logs.
- `pytest tests`: 201 passed, 11 deselected.

## Notas

- La imagen publicada en Docker Hub (`edefrutos/edefrutos-blog:latest`) se
  construyó con el `Dockerfile` anterior y tiene el fallo de `instance/`. Hay
  que reconstruirla y volver a publicarla.
- Con 2 workers de Gunicorn, `create_app()` se ejecuta dos veces y el aviso
  aparece duplicado. Ya pasaba antes y no tiene efecto funcional.
- Los logs de despliegues anteriores no contienen `admin_seed_password_generated`,
  porque el logger `app` estaba desactivado. Las contraseñas generadas entonces
  no llegaron a escribirse, pero tampoco eran recuperables.
