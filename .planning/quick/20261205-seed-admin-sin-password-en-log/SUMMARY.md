---
type: quick
slug: seed-admin-sin-password-en-log
status: complete
completed: 2026-12-05
---

# Resumen: la contraseña del admin ya no se registra en el log

## Hecho

- `app.py:_seed_admin()`: fuera de dev/testing explícito y sin
  `ADMIN_SEED_PASSWORD`, ya no genera una contraseña. Registra un aviso
  `admin_seed_skipped` sin datos sensibles y no crea el admin. Se elimina
  `import secrets`, que ya no se usaba.
- `tests/unit/test_admin_seed.py`: el test de contraseña aleatoria pasa a ser
  `test_seed_admin_not_allowed_without_env_var_skips_admin`.
- Docs: `.env.example`, `DEPLOY.md` §7 y `Flask Blog CMS.md` explican el evento
  `admin_seed_skipped` y remiten a `create_admin.py`.

## Verificación

- `pytest tests`: 196 passed, 11 deselected. Sin regresiones.
- `pyright app.py`: 0 errores.

## Impacto

- Un despliegue nuevo sin `ADMIN_SEED_PASSWORD` arranca sin admin hasta
  ejecutar `create_admin.py`. Las bases de datos existentes no cambian.
- Logs antiguos con `admin_seed_password_generated` pueden contener
  contraseñas de despliegues previos. Si alguno se arrancó así, conviene
  cambiar esa contraseña.

## Pendiente (fuera de alcance)

- `app_complex.py` (versión de referencia inactiva) sigue sembrando
  `admin123` sin condiciones.
