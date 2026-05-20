# Phase 8: Views strict (Ola B) - Context

**Gathered:** 2026-05-20
**Status:** Ready for planning

<domain>
## Phase Boundary

Endurecer la capa `views/` para Pyright strict: `api.py`, `main.py`, `admin.py` y `auth.py` pasan análisis sin el bloque relajado de `executionEnvironments` para `views/`. Cada archivo entra en `strict[]` cuando esté limpio; al cerrar la fase se elimina el bloque `views/` del config.

Fuera de alcance: eliminar por completo `executionEnvironments` (fase 9 / TYPE-09), cambios de comportamiento HTTP, nuevos tests E2E, refactor de lógica de negocio.
</domain>

<decisions>
## Implementation Decisions

### Orden de trabajo (D-01)
- **Secuencia:** `views/api.py` → `views/main.py` → `views/admin.py` → `views/auth.py`
- Rationale: menos errores históricos primero; auth y admin al final

### Flask-Login (D-02)
- **`cast(User, current_user)`** en vistas que acceden a atributos de usuario autenticado
- No crear módulo `_typing.py` ni stub global de proxy en esta fase
- Rutas públicas sin `current_user` tipado salvo que usen el proxy

### WTForms (D-03)
- **Helpers** `_form_str(field)` / equivalentes tras `validate_on_submit()` (alinear con patrón existente en `main.py`: `(form.field.data or '').strip()`)
- Evitar subclases TypedForm en esta fase

### Uploads (D-04)
- **Mantener** patrón `BytesIO(raw_bytes)` + `optimize_image_bytes_for_upload` en admin/auth
- Solo anotar `FileStorage` y retornos; no extraer helper compartido nuevo

### Decoradores (D-05)
- **`cast(F, wrapper)`** en decoradores custom (`admin_required` ya lo hace)
- Revisar `rate_limited` en `main.contact` si Pyright reporta `reportUntypedFunctionDecorator`
- No relajar `reportUntypedFunctionDecorator` vía config para toda `views/`

### Transición pyrightconfig (D-06)
- **Incremental:** añadir cada `views/*.py` a `strict[]` cuando `pyright <archivo>` → 0 errores
- **Último paso:** eliminar objeto `executionEnvironments` con `"root": "views"`
- Corregir JSON inválido en `pyrightconfig.json` si persiste (coma trailing en array)

### Heredado de fase 7 (D-07)
- Política **type: ignore** solo con comentario en línea anterior (por qué / cuándo quitar)
- No romper `pytest tests/ --cov-fail-under=70` ni workflow **Type Checking**

### Patrón mail/utils (D-08)
- Reutilizar idea de `_flask_app()` / `getattr(current_app, '_get_current_object')()` solo si una view lo necesita fuera de request context; preferir `current_app.config` vía helpers locales si surgen errores

### Claude's Discretion
- Stubs adicionales en `typings/` (werkzeug, wtforms) solo si imprescindibles
- Commits atómicos por archivo o por par api+main
- Tipado de respuestas `jsonify` en `api.py` con `dict[str, Any]` o TypedDict mínimo

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Type safety rollout
- `.planning/intel/PYRIGHT-ROLLOUT.md` — Ola B, errores históricos por archivo
- `pyrightconfig.json` — bloque `executionEnvironments` root `views`

### Prior phase
- `.planning/phases/07-utils-strict-ola-a/07-CONTEXT.md` — incremental strict[], política ignore

### Requirements
- `.planning/REQUIREMENTS.md` — TYPE-08

### Code targets
- `views/api.py` — JSON API pública
- `views/main.py` — blog, contacto (`ContactForm`, `rate_limited`)
- `views/admin.py` — CMS, uploads, export WXR
- `views/auth.py` — login, registro, perfil, avatar, reset password
- `typings/flask_login/__init__.pyi`, `typings/flask_wtf/`
- `utils/rate_limit.py` — decorador usado en contacto

### Tests
- `tests/integration/test_auth_csrf.py`, `test_contact.py`, `test_functional.py`
- `tests/unit/` — sin regresión

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `admin_required` ya usa `cast(F, wrapper)` — patrón para otros decoradores
- `Post.__init__` keyword-only tipado (admin)
- `FileStorage` + `BytesIO` en auth/admin uploads
- `main.py` strip en campos WTForms tras validación

### Established Patterns
- `ResponseReturnValue` en todas las vistas
- Models en strict — queries ORM bien tipadas
- Utils en strict — imports desde mail/rate_limit/wxr OK

### Integration Points
- `app.py` registra blueprints; CSRF exempt en api
- Fase 9 depende de views strict para `pyright` global 0 errors sin relajaciones

</code_context>

<specifics>
## Specific Ideas

- Misma cadencia que fase 7: verificar archivo aislado antes de `strict[]`
- Estimación rollout: api ~5, main ~6, admin ~39, auth ~55 errores (PYRIGHT-ROLLOUT)

</specifics>

<deferred>
## Deferred Ideas

- Helper `_current_user()` centralizado — posible si cast repetido es ruidoso
- `views/_typing.py` con helpers de formulario compartidos — solo si se repite mucho
- TYPE-09 / eliminar último `executionEnvironments` — fase 9
- Helper `read_upload_bytes` compartido — no en esta fase

</deferred>

---

*Phase: 08-views-strict-ola-b*
*Context gathered: 2026-05-20*
