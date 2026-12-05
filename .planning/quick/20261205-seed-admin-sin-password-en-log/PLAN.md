---
type: quick
slug: seed-admin-sin-password-en-log
created: 2026-12-05
origin: /code-review 7c02351...HEAD (eje Standards, hallazgo app.py:337-345)
---

# Quick: no registrar la contraseña del admin en el log

## Problema

Fuera de dev/testing explícito y sin `ADMIN_SEED_PASSWORD`, `_seed_admin()`
genera una contraseña aleatoria y la escribe en claro en el log
(`password=seed_password`). De ahí pasa a journald, `docker logs` o
agregadores con retención. Choca con la regla de CLAUDE.md «Nunca se almacena
password en texto plano».

## Decisión (usuario, 2026-12-05)

No crear el admin por defecto en ese caso. Registrar un aviso sin la
contraseña que indique definir `ADMIN_SEED_PASSWORD` o usar `create_admin.py`.

## Cambios

1. `app.py:_seed_admin()`: sin variable y sin permiso de `admin123`, aviso
   `admin_seed_skipped` y `return`. Se elimina `import secrets` si queda sin uso.
2. `tests/unit/test_admin_seed.py`: el test de contraseña aleatoria pasa a
   comprobar que no se crea el admin.
3. Docs: `.env.example`, `DEPLOY.md`, `Flask Blog CMS.md`.

## Verificación

- `pytest tests` sin regresiones; `pyright app.py` con 0 errores.
