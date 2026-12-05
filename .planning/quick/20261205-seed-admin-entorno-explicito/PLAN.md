---
type: quick
slug: seed-admin-entorno-explicito
created: 2026-12-05
origin: /code-review 7c02351...HEAD (eje Spec, hallazgo c1)
---

# Quick: `admin123` solo con entorno dev/testing explícito

## Problema

`_seed_admin()` decide con `app.debug`. Si `FLASK_ENV` no está definida,
`create_app()` toma `'development'` por defecto (`DEBUG=True`) y siembra
`admin`/`admin123`. El `Dockerfile` no define `FLASK_ENV` y `.dockerignore`
excluye `.env`, así que un contenedor recién creado expone la credencial pública.

## Cambios

1. `app.py:create_app()` — calcular `ADMIN_SEED_ALLOW_DEFAULT_PASSWORD`:
   `True` solo si el entorno se declaró explícitamente (argumento
   `config_name` o `FLASK_ENV`) y es `development` o `testing`. El fallback
   implícito a `'development'` ya no lo habilita. Mismo `config_key` que antes.
2. `app.py:_seed_admin()` — usar esa clave en lugar de `app.debug`.
3. `tests/unit/test_admin_seed.py` — `monkeypatch.setitem(app.config, ...)`
   en lugar de mutar `app.debug`; `delenv('ADMIN_SEED_PASSWORD')` en el test de
   dev; tests nuevos de `create_app()` con `FLASK_ENV` sin definir y con
   `FLASK_ENV=development`; restaurar el admin mediante fixture.
4. Docs: `.env.example`, `DEPLOY.md`, `Flask Blog CMS.md:333`.

## Fuera de alcance

- `ENV FLASK_ENV=production` en el `Dockerfile`: activaría `SESSION_COOKIE_SECURE`
  y rompería el login en despliegues Docker servidos por HTTP plano. Con el
  cambio 1 el contenedor ya no siembra `admin123`; se deja como recomendación.
- Contraseña generada en el log (hallazgo de estándares): decisión aparte.

## Verificación

- `pytest tests/unit/test_admin_seed.py` y suite unitaria completa sin regresiones.
- Pyright estricto sin errores nuevos en `app.py` si aplica.
