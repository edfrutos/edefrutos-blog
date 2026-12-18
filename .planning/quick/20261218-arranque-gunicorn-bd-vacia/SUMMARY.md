---
type: quick
slug: arranque-gunicorn-bd-vacia
status: complete
completed: 2026-12-18
---

# Resumen

- `gunicorn --preload` en el `Dockerfile`: migraciones y admin inicial una sola vez, en el maestro. `create_app()` cierra el pool (`db.engine.dispose()`, fuera de tests) para que los workers no hereden conexiones.
- `_seed_admin()` tolera que otro proceso cree el admin a la vez (`IntegrityError` → rollback); `_admin_exists()` aparte. Test nuevo `test_seed_admin_tolerates_concurrent_creation` (fallaba sin el cambio).
- `.dockerignore`: la imagen ya no lleva `.venv-sandbox`, subidas de desarrollo, cachés ni planificación (/app: 133 MB → 2,2 MB).
- Verificado: 557 passed; Pyright 0 errores en `app.py`. Imagen con BD vacía y volúmenes: 2 workers arrancan, `/health` sano, un solo admin, migración `i47postsends01`, `/blog` y estáticos 200, y sigue sana tras `docker restart`.
