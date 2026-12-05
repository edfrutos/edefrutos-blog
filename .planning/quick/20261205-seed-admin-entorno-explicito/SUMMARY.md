---
type: quick
slug: seed-admin-entorno-explicito
status: complete
completed: 2026-12-05
---

# Resumen: `admin123` solo con entorno dev/testing explícito

## Hecho

- `app.py`: nueva `_admin_seed_allows_default_password(config_name)`. Devuelve
  `True` solo si `create_app()` recibe `development`/`testing` o `FLASK_ENV` vale
  eso. `create_app()` guarda el resultado en
  `app.config['ADMIN_SEED_ALLOW_DEFAULT_PASSWORD']` y `_seed_admin()` lo usa en
  lugar de `app.debug`. `create_app()` sigue resolviendo `config_key` igual:
  sin `FLASK_ENV` → `'default'` (DevelopmentConfig).
- `tests/unit/test_admin_seed.py`: fixture `no_admin` (borra y vuelve a sembrar
  el admin), `monkeypatch.setitem` en lugar de mutar `app.debug`,
  `delenv('ADMIN_SEED_PASSWORD')` en el test de dev y 10 tests nuevos de la
  función de decisión. Incluyen `FLASK_ENV` sin definir (caso Docker), vacía y
  `staging`. Se prueba la función pura sin crear apps de producción/desarrollo,
  para no tocar `instance/app.db`.
- Docs: `.env.example`, `DEPLOY.md` y `Flask Blog CMS.md` reflejan la regla nueva.

## Verificación

- `pytest tests`: 196 passed, 11 deselected (antes 186). Sin regresiones.
- `pyright app.py`: 0 errores. Se usa `cast(dict[str, Any], app.config)`, como
  en `utils/logging_config.py`.

## Impacto

- Entornos locales sin `FLASK_ENV` (ni `.env`) que aún no tengan admin
  recibirán una contraseña aleatoria en el log en lugar de `admin123`.
  `.env.example` ya define `FLASK_ENV=development`. Las bases de datos
  existentes no cambian, porque el seed solo actúa si no existe `admin`.

## Pendiente (fuera de alcance)

- `ENV FLASK_ENV=production` en el `Dockerfile`: activa `SESSION_COOKIE_SECURE`
  y exige HTTPS delante del contenedor.
- La contraseña generada se sigue registrando en claro en el log.
