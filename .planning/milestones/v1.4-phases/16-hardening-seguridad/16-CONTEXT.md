# Phase 16: Hardening seguridad - Context

**Gathered:** 2026-05-21
**Status:** Ready for planning

<domain>
## Phase Boundary

Validar el parámetro `next=` en login para impedir open redirects a URLs externas. Rutas internas válidas deben seguir funcionando. Prueba de regresión HTTP (SEC-01b). Sin rate limit en auth, sin otros hardenings, sin cambios fuera de `views/auth.py` + helper + tests + template login.

</domain>

<decisions>
## Implementation Decisions

### Regla de URL segura
- **D-01:** Extraer helper reutilizable `is_safe_redirect_target(target: str | None) -> str | None` en `utils/url_safe.py` (Pyright strict). Retorna el path seguro o `None`.
- **D-02:** Aceptar solo paths relativos de aplicación: string no vacío, empieza por exactamente un `/`, **no** empieza por `//`.
- **D-03:** Rechazar explícitamente: URLs absolutas (`https://`, `http://`), protocol-relative (`//evil.com`), backslashes, strings con esquema o netloc (`werkzeug.urls.url_parse` — `netloc` vacío y sin `scheme`).
- **D-04:** No whitelist de rutas concretas — cualquier path interno `/...` es válido si pasa las reglas anteriores (suficiente para `/admin`, `/blog`, etc.).

### Destino fallback
- **D-05:** Si `next` ausente, inválido o externo → `url_for('main.blog')` (comportamiento seguro por defecto, igual que hoy sin `next`).
- **D-06:** No loguear ni flash warning al usuario por `next` malicioso — redirect silencioso a blog (evita dar pistas a atacantes).

### Persistencia de `next` en el formulario
- **D-07:** El formulario POST actual pierde `next` del query string. Añadir `<input type="hidden" name="next">` en `templates/auth/login.html` cuando `request.args.get('next')` exista en GET.
- **D-08:** En `login()` POST: leer `next` de `request.form.get('next')` primero, fallback a `request.args.get('next')`; **siempre** pasar por `is_safe_redirect_target()` antes de `redirect()`.
- **D-09:** Si el hidden `next` en GET es inválido, no renderizar el hidden field (no propagar URLs maliciosas al HTML).

### Tests (SEC-01b)
- **D-10:** Tests unitarios de `utils/url_safe.py`: paths válidos (`/blog`, `/admin/post/new`), inválidos (`https://evil.com`, `//evil.com`, `/\\evil`, vacío).
- **D-11:** Test integración HTTP en `tests/integration/` (nuevo archivo o ampliar `test_auth_csrf.py`): flujo GET `/auth/login?next=https://evil.com` → POST credenciales válidas + CSRF → assert 302 y `Location` contiene `/blog`, **no** `evil.com`.
- **D-12:** Test integración: `next=/admin` (o ruta interna admin) → POST login → redirect a esa ruta interna.
- **D-13:** Sin prueba browser nueva obligatoria — la prueba HTTP de integración cubre SEC-01b; suite Playwright existente debe seguir verde.

### Claude's Discretion
- Nombre exacto del helper y firma si equivalente semántica.
- Ubicación de la prueba HTTP (archivo nuevo `test_auth_redirect.py` vs extensión de existente).
- Añadir `utils/url_safe.py` a `strict[]` en pyrightconfig.

</decisions>

<canonical_refs>
## Canonical References

### Requirements & roadmap
- `.planning/REQUIREMENTS.md` — SEC-01, SEC-01b
- `.planning/ROADMAP.md` — Phase 16 success criteria

### Vulnerability & code
- `.planning/codebase/CONCERNS.md` — Open Redirect Vulnerability (auth.py)
- `views/auth.py` — `login()` líneas 64–66 (punto de fix)
- `templates/auth/login.html` — formulario sin hidden `next` hoy
- `tests/integration/test_auth_csrf.py` — patrón CSRF + login 302
- `tests/integration/conftest.py` — `csrf_client`, `extract_csrf_token`

### Patterns
- `.planning/phases/15-rate-limit-redis/15-01-SUMMARY.md` — helper en utils + strict pyright
- `pyrightconfig.json` — array `strict`

No external specs — requirements fully in decisions above.

</canonical_refs>

<code_context>
## Existing Code Insights

### Vulnerability
```python
next_page = request.args.get('next')
return redirect(next_page or url_for('main.blog'))
```
Acepta cualquier string, incluido `https://evil.com`.

### Reusable Assets
- `extract_csrf_token` + `csrf_client` — base para prueba HTTP POST login.
- Patrón utils estrictos (`utils/sentry_config.py`, `utils/rate_limit_backend.py`).

### Established Patterns
- Validación en helper utils; view delgada.
- Tests integración en `tests/integration/` con CSRF activo.
- Docstrings en español.

### Integration Points
- `views/auth.py` — `login()` POST redirect.
- `templates/auth/login.html` — hidden field condicional.
- Nuevo `utils/url_safe.py`.

</code_context>

<specifics>
## Specific Ideas

Usuario omitió selección interactiva de áreas → defaults recomendados del milestone (mismo patrón que fases 13–15).
Prioridad: cerrar open redirect con mínimo diff; preservar UX de redirect interno legítimo vía hidden field.

</specifics>

<deferred>
## Deferred Ideas

- Rate limit en login/register/forgot-password — fuera de scope v1.4
- Validación open redirect en otras vistas — no detectadas en scope
- Trust X-Forwarded-For para IP — backlog infra nginx
- Whitelist estricta de rutas post-login — innecesaria con regla path-relative

</deferred>

---

*Phase: 16-hardening-seguridad*
*Context gathered: 2026-05-21*
