---
type: quick
slug: arranque-gunicorn-bd-vacia
created: 2026-12-18
origin: prueba de la imagen de producción antes del despliegue real (sección 7 de .planning/v2.2-UAT.md)
---

# Quick: la imagen arranca con una base de datos vacía

## Problema

`app:app` llama a `create_app()` al importarse y cada worker de Gunicorn lo importa por su cuenta. Con la BD vacía y `ADMIN_SEED_PASSWORD`, los dos workers ven que no hay admin e intentan insertarlo: uno falla con `UNIQUE constraint failed: users.username`, el worker no arranca y Gunicorn se apaga entero ("Worker failed to boot"). Las migraciones de Alembic también corren dos veces a la vez.

## Cambios

- `Dockerfile`: `gunicorn --preload`. `create_app()` (migraciones + siembra) se ejecuta una vez en el maestro, antes de crear los workers.
- `create_app()`: tras migrar y sembrar, `db.engine.dispose()` (fuera de tests) para que los workers no hereden conexiones abiertas en el maestro.
- `_seed_admin()`: si otro proceso crea el admin entre la comprobación y el `commit` (`IntegrityError`), rollback y sigue. Lo cubre `_admin_exists()`, separado para poder probar la carrera.
- `.dockerignore`: fuera `.venv*/`, `static/uploads/`, cachés de herramientas (`.mypy_cache`, `.opencode`, `.codegraph`…), `.planning/`, `tests/`… (/app pasa de 133 MB a 2,2 MB y no viajan subidas de desarrollo).

## Verificación

Test unitario de la carrera (`_admin_exists` → False con el admin ya creado: sin excepción y un solo admin). Suite completa. Imagen local con volúmenes y BD vacía: `/health` sano, un solo admin, login correcto.
