# Pyright: rollout gradual de tipado estricto

**Creado:** 2026-05-20  
**Última actualización:** 2026-05-20 — Ola C completada (milestone v1.2)  
**Estado CI:** ✅ [Type Checking](https://github.com/edfrutos/edefrutos-blog/actions/workflows/type-check.yml) en verde  
**Relacionado:** TYPE-05 (v1.0), TYPE-06–09 (v1.2)

## Resumen

El job **Type Checking** ejecuta `pyright` sobre `models/`, `views/`, `utils/`, `app.py` y `config/` con modo global `strict`. Tras el rollout por capas (Olas A–C), **no quedan `executionEnvironments` relajados** y el análisis completo reporta **0 errores**.

## Estado actual por capa

| Capa | Modo Pyright | Errores |
|------|----------------|---------|
| `models/` | **strict** | 0 |
| `config/` | **strict** | 0 |
| `app.py` | strict global (no en `strict[]`) | 0 |
| `utils/image_helpers.py` | **strict** | 0 |
| `utils/logging_config.py` | **strict** | 0 |
| `utils/rate_limit.py` | **strict** | 0 |
| `utils/markdown_helpers.py` | **strict** | 0 |
| `utils/mail.py` | **strict** | 0 |
| `utils/wxr.py` | **strict** | 0 |
| `views/api.py` | **strict** | 0 |
| `views/main.py` | **strict** | 0 |
| `views/admin.py` | **strict** | 0 |
| `views/auth.py` | **strict** | 0 |

## Configuración (`pyrightconfig.json`)

### Incluido en análisis

```
models/, views/, utils/, app.py, config/
```

Excluido: `migrations/`, `instance/`, `.venv/`.

### Zona strict (`strict[]`)

- `models`, `config`
- `utils/image_helpers.py`, `utils/logging_config.py`, `utils/rate_limit.py`, `utils/markdown_helpers.py`, `utils/mail.py`, `utils/wxr.py`
- `views/api.py`, `views/main.py`, `views/admin.py`, `views/auth.py`

### `executionEnvironments`

**Eliminado** (fases 7–8). No hay diagnósticos relajados por carpeta.

### Stubs locales (`typings/`)

| Paquete | Uso |
|---------|-----|
| `flask_login` | `UserMixin`, `login_user`, `logout_user`, `LoginManager` |
| `flask_bcrypt` | `generate_password_hash`, `check_password_hash` |
| `flask_mail` | `Message`, `Mail` |
| `flask_wtf` | `FlaskForm.validate_on_submit` |
| `flask_wtf/csrf` | `CSRFProtect` |
| `flask_log_request_id` | request id middleware |

## Patrones de tipado (views/utils)

- `cast(User, current_user)` y `cast(User | None, User.query...first())` para SQLAlchemy + Flask-Login
- Helpers `_app_cfg()`, `_cfg_str`, `_cfg_set_str` para `current_app.config`
- `cast(list[Post], query.all())` en listados admin
- `_flask_app()` + `getattr(current_app, '_get_current_object')()` en `utils/mail.py` (cola en hilo)
- `cast(F, wrapper)` en decoradores (`admin_required`, `rate_limited`)

## Historial del rollout

### Ola A — `utils/` ✅ Fase 7

`rate_limit`, `markdown_helpers`, `mail`, `wxr` en `strict[]`; bloque `executionEnvironments` de `utils/` eliminado.

### Ola B — `views/` ✅ Fase 8

`api`, `main`, `admin`, `auth` en `strict[]`; bloque `executionEnvironments` de `views/` eliminado.

### Ola C — Verificación ✅ Fase 9

1. `pyright` → 0 errors, 0 warnings
2. CI **Type Checking** + **Tests** en verde en `main`
3. Este documento y REQUIREMENTS actualizados (`app.py` sigue fuera de `strict[]` por rutas Flask)

## Comandos útiles

```bash
# Análisis completo (coincide con CI)
pyright

# Capa concreta
pyright views/auth.py

# Suite con cobertura
.venv/bin/pytest tests/ -q --cov-fail-under=70
```

## Trazabilidad

| ID | Descripción | Milestone | Estado |
|----|-------------|-----------|--------|
| TYPE-05 | CI type check sin errores | v1.0 | ✅ |
| TYPE-06 | Strict en `utils/mail`, `utils/wxr` | v1.2 | ✅ |
| TYPE-07 | Resto `utils/` strict | v1.2 | ✅ |
| TYPE-08 | `views/` strict | v1.2 | ✅ |
| TYPE-09 | Sin `executionEnvironments`; CI 0 errores | v1.2 | ✅ |

Ver: `.planning/REQUIREMENTS.md`, `.planning/STATE.md`
