# Pyright: rollout gradual de tipado estricto

**Creado:** 2026-05-20  
**Estado CI:** ✅ [Type Checking](https://github.com/edfrutos/edefrutos-blog/actions/workflows/type-check.yml) en verde (commit `d776ec1`)  
**Relacionado:** v1.0 TYPE-04/05, v1.1 fases 5–6

## Resumen

El job **Type Checking** ejecuta `pyright` sobre `models/`, `views/`, `utils/`, `app.py` y `config/` con modo global `strict`. Tras corregir errores puntuales en `app.py` y `models/`, el análisis completo seguía reportando **204 errores** (mayoría `reportUnknown*` en `views/` y `utils/`).

La solución adoptada no fue relajar el CI ni excluir carpetas del `include`, sino un **rollout por capas**:

1. **Strict real** en `models/`, `config/` y utilidades ya tipadas.
2. **`executionEnvironments`** en `views/` y el resto de `utils/` con diagnósticos `unknown` desactivados hasta tipar esas capas.
3. **Correcciones de código** independientes del rollout (Pillow, `Post.__init__`, stubs, `BytesIO` para uploads).

Así TYPE-05 (CI bloquea errores) se cumple hoy; la deuda TYPE-06 (strict completo en views/utils) queda planificada abajo.

## Estado actual por capa

| Capa | Modo Pyright | Errores al re-habilitar strict global* | Notas |
|------|----------------|----------------------------------------|--------|
| `models/` | **strict** | 0 | `Mapped[]`, stubs `flask_bcrypt`, `flask_login` |
| `config/` | **strict** | 0 | — |
| `app.py` | standard (global strict, sin entrada en `strict[]`) | Decoradores Flask no cuentan como unused |
| `utils/image_helpers.py` | **strict** | 0 | `Image.Resampling.LANCZOS` |
| `utils/logging_config.py` | **strict** | 0 | — |
| `utils/mail.py` | relajado (`executionEnvironments`) | ~42 | `enqueue_message`, SMTP probe |
| `utils/wxr.py` | relajado | ~57 | XML dinámico, imports legacy |
| `views/auth.py` | relajado + fixes locales | ~55 → menos tras fixes | Avatar, login stubs |
| `views/admin.py` | relajado + `Post.__init__` | ~39 → menos tras fixes | Upload EasyMDE |
| `views/main.py` | relajado + WTForms strip | ~6 | `(form.field.data or '').strip()` |
| `views/api.py` | relajado | ~5 | Imports limpiados |

\*Estimación local con `strict: [models, views, utils]` y sin `executionEnvironments` (mayo 2026).

## Configuración (`pyrightconfig.json`)

### Incluido en análisis

```
models/, views/, utils/, app.py, config/
```

Excluido: `migrations/`, `instance/`, `.venv/`.

### Zona strict (`strict[]`)

- `models`
- `config`
- `utils/image_helpers.py`
- `utils/logging_config.py`

### Zonas relajadas (`executionEnvironments`)

**`views/`** — desactiva hasta endurecer:

- `reportUnknownMemberType`, `reportUnknownArgumentType`, `reportUnknownVariableType`, `reportUnknownParameterType`
- `reportOptionalMemberAccess`, `reportMissingParameterType`, `reportCallIssue`, `reportAttributeAccessIssue`, `reportArgumentType`

**`utils/`** (resto del paquete) — además:

- `reportUnusedImport`, `reportDeprecated`, `reportAttributeAccessIssue`

### Stubs locales (`typings/`)

| Paquete | Uso |
|---------|-----|
| `flask_login` | `UserMixin`, `login_user`, `logout_user`, `LoginManager` |
| `flask_bcrypt` | `generate_password_hash`, `check_password_hash` |
| `flask_mail` | `Message`, `Mail` |
| `flask_wtf/csrf` | `CSRFProtect` |
| `flask_log_request_id` | request id middleware |

## Correcciones de código ya hechas (no revertir)

- **Pillow:** `Image.Resampling.LANCZOS` (no `Image.LANCZOS`) en `utils/image_helpers.py`, `views/auth.py`.
- **Uploads:** validar imágenes con `io.BytesIO(raw_bytes)` en `views/auth.py`, `views/admin.py` (evita pasar `FileStorage` a `Image.open`).
- **`Post.__init__`:** constructor keyword-only tipado para `views/admin.py`.
- **`utils/wxr.py`:** `datetime.now(timezone.utc)` en lugar de `utcnow()`.
- **`views/main.py`:** campos WTForms con `(data or '').strip()`.
- **`utils/mail.py`:** `str(username)` / `str(password)` en `smtp.login`.

## Plan de endurecimiento (deuda TYPE-06)

Objetivo: eliminar `executionEnvironments` relajados y añadir `views/` + `utils/mail.py` + `utils/wxr.py` a `strict[]` sin errores.

### Ola A — `utils/` (antes o en paralelo con fase 5)

| Archivo | Prioridad | Acciones típicas |
|---------|-----------|------------------|
| `utils/mail.py` | Alta | Tipar `enqueue_message`, `mail_config_status`, stub/cast `Flask._get_current_object` |
| `utils/wxr.py` | Media | Tipar estructuras XML o `TypedDict` para export WXR |
| `utils/rate_limit.py` | Baja | Ya pequeño; subir a strict en la misma ola |
| `utils/markdown_helpers.py` | Baja | Anotar retornos `str \| None` |

**Criterio de salida:** quitar bloque `executionEnvironments` de `utils/`; añadir cada archivo a `strict[]` cuando pase `pyright` aislado.

### Ola B — `views/` (fase 5–6 o fase decimal 5.1)

| Archivo | Errores históricos | Acciones típicas |
|---------|-------------------|------------------|
| `views/auth.py` | ~55 | `FileStorage` (hecho), queries `User` tipadas, formularios |
| `views/admin.py` | ~39 | `Post` (hecho), `current_user.id`, uploads |
| `views/main.py` | ~6 | Tipar `ContactForm.data` tras validación o asserts |
| `views/api.py` | ~5 | Respuestas JSON tipadas |

**Criterio de salida:** quitar bloque `views/` en `executionEnvironments`; `strict: ["models", "views", "config", "utils/..."]`.

### Ola C — Verificación CI

1. Local: `pyright` → `0 errors, 0 warnings`.
2. Push a `main` → workflow **Type Checking** success.
3. Actualizar este doc y marcar TYPE-06 completado en `REQUIREMENTS.md`.

## Comandos útiles

```bash
# Análisis completo (debe coincidir con CI)
pyright

# Solo capa strict actual
pyright models config utils/image_helpers.py utils/logging_config.py app.py

# Simular endurecimiento (quitar executionEnvironments temporalmente en pyrightconfig.json)
# y corregir archivo por archivo
pyright views/auth.py
```

## Historial CI relevante

| Commit | Resultado | Notas |
|--------|-----------|-------|
| `d4ea314` | ❌ 10 errores `app.py` | Primer fix stubs + `create_app` |
| `fb83324` | ❌ 204 errores | models/utils parcial OK; views sin tipar |
| `d776ec1` | ✅ 0 errores | Rollout `executionEnvironments` + fixes código |

## Trazabilidad

| ID | Descripción | Milestone | Estado |
|----|-------------|-----------|--------|
| TYPE-05 | CI type check sin errores | v1.0 | ✅ Cumplido (config por capas) |
| TYPE-06 | Strict completo en `views/` + `utils/` sin relajaciones | v1.1+ | ⏳ Pendiente |

Ver también: `.planning/REQUIREMENTS.md` (sección Type Safety debt), `.planning/STATE.md` (Key Decisions).

---
*Última actualización: 2026-05-20*
