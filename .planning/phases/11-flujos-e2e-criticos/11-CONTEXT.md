# Phase 11: Flujos E2E críticos — Context

**Gathered:** 2026-05-20
**Status:** Ready for planning

<domain>
## Phase Boundary

Automatizar en Playwright los tres journeys de TEST-12: login admin con sesión, crear/publicar entrada desde el panel, y envío del formulario de contacto con CSRF válido.

**Fuera de alcance:** workflow GitHub Actions E2E (fase 12), multi-navegador, visual regression, sustituir tests HTTP de integración, pruebas de EasyMDE avanzadas (subida de imágenes, toolbar).

</domain>

<decisions>
## Implementation Decisions

### Configuración E2E (evolución fase 10)
- **D-01:** `create_app('testing')` con **`WTF_CSRF_ENABLED = True`** en `e2e_app` (session) — alinea login, admin y contacto con producción e integración TEST-07/08
- **D-02:** Mantener SQLite `:memory:` y servidor Werkzeug en thread (sin cambios en `live_server`)
- **D-03:** `autouse` en `tests/e2e/conftest.py`: limpiar `utils.rate_limit._rate_limit_storage` entre casos (mismo patrón que `tests/integration/conftest.py`) para no bloquear contacto (3 req/h)

### Autenticación E2E
- **D-04:** Login **vía UI** en cada flujo que lo requiera (`/auth/login` → credenciales `admin` / `admin123` del seed)
- **D-05:** Tras login exitoso, aserción: URL contiene `/blog` o enlace admin visible (`Panel de administración` / `Posts` en navbar)
- **D-06:** Fixture opcional `logged_in_page` (function-scoped): realiza login UI y devuelve `page` — reutilizable en post E2E; no usar `storage_state` en v1.3

### Publicar post E2E
- **D-07:** Navegar a `/admin/post/new` tras login; título **único** por ejecución (`E2E-{uuid}`) para evitar colisiones en BD memoria compartida session
- **D-08:** Contenido Markdown: rellenar **`.CodeMirror textarea`** (EasyMDE); si falla, fallback `textarea#content` con `fill(..., force=True)` antes de submit
- **D-09:** Publicar con `button[name="action"][value="publish"]` (texto botón «Publicar»)
- **D-10:** Verificar éxito en **listado público** `/blog` — `get_by_role('heading', name=título)` o texto del título visible (post publicado)

### Contacto E2E
- **D-11:** `monkeypatch` autouse (session o function) de `utils.mail.enqueue_message` en `tests/e2e/conftest` — capturar llamadas sin SMTP (réplica TEST-08)
- **D-12:** Flujo: `GET /contacto` → extraer `csrf_token` del HTML (reutilizar lógica de `tests/integration/conftest.extract_csrf_token` en `tests/e2e/helpers.py`)
- **D-13:** Rellenar campos por label/role: Nombre, Email, Asunto, Mensaje (≥10 chars); honeypot `website` vacío
- **D-14:** Aserción UI: flash `.flash.success` con texto «Tu mensaje ha sido enviado»; aserción mock: `context == 'contact_form'`

### Organización de la suite
- **D-15:** Tres módulos bajo `tests/e2e/`: `test_login_admin.py`, `test_publish_post.py`, `test_contact_form.py` — cada uno con `pytestmark = pytest.mark.e2e`
- **D-16:** Selectores preferidos: `get_by_role`, `get_by_label`, `locator` con ids estables (`#username`, `#password`); evitar XPath frágiles
- **D-17:** Timeouts: usar `expect(...)` de Playwright (default 5s); sin reintentos custom salvo documentar en SUMMARY si flaky

### Claude's Discretion
- Implementación de `logged_in_page` vs login inline en cada archivo
- Orden de ejecución de los tres módulos (independientes si BD aislada por session — comparten app session-scoped; títulos únicos evitan choques)
- Si hace falta `page.wait_for_load_state('networkidle')` tras CDN EasyMDE en post form

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Requisitos y fase anterior
- `.planning/ROADMAP.md` — Phase 11 success criteria
- `.planning/REQUIREMENTS.md` — TEST-12
- `.planning/phases/10-infraestructura-playwright/10-CONTEXT.md` — infra Playwright
- `.planning/phases/10-infraestructura-playwright/10-01-SUMMARY.md` — comando E2E con `-o addopts="-ra"`

### Código de aplicación
- `views/auth.py` — `login`
- `views/admin.py` — `post_new` (action `publish`, campos `title`, `content`)
- `views/main.py` — `contacto`, rate limit, flash éxito
- `forms/contact.py` — `ContactForm` fields
- `templates/auth/login.html` — `csrf_token`, `username`, `password`
- `templates/admin/post_form.html` — EasyMDE, botón Publicar
- `templates/contact.html` — WTForms labels
- `templates/base.html` — flashes, navbar admin

### Patrones HTTP existentes (paridad)
- `tests/integration/test_auth_csrf.py` — login con CSRF
- `tests/integration/test_contact.py` — payload contacto + mock mail
- `tests/integration/conftest.py` — `extract_csrf_token`, `clear_rate_limits`
- `tests/e2e/conftest.py` — `live_server`, `admin_user`, constantes admin

### Documentación
- https://playwright.dev/python/docs/locators
- https://playwright.dev/python/docs/writing-tests — assertions con `expect`
</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `tests/e2e/conftest.py` — extender `e2e_app` con CSRF on, mail mock, rate limit cleanup
- `tests/integration/conftest.py` — copiar/adaptar `extract_csrf_token` a `tests/e2e/helpers.py`
- `tests/conftest.py` — constantes `ADMIN_USERNAME` / `ADMIN_PASSWORD`

### Established Patterns
- Integración ya valida login CSRF y contacto mock; E2E valida la misma lógica con render real + cookies de sesión
- Admin post requiere JS (EasyMDE CDN) — primer load puede ser más lento; planificar `expect` con timeout generoso solo en post form
- Comando suite: `pytest -o addopts="-ra" -m e2e tests/e2e/`

### Integration Points
- Modificar solo `tests/e2e/*` y opcionalmente ampliar README E2E con los tres flujos
- No modificar `.github/workflows/` (fase 12)

</code_context>

<specifics>
## Specific Ideas

- Priorizar aserciones de outcome visible al usuario (flash, título en blog) sobre detalles internos de BD
- Título de post con prefijo `E2E-` facilita grep y limpieza mental en logs

</specifics>

<deferred>
## Deferred Ideas

- `storage_state` para acelerar login — fase futura si la suite crece
- E2E subida de imagen en EasyMDE — fuera de TEST-12
- CI headless — Phase 12 (TEST-13)
- Activar CSRF solo en contacto con app factory dual — innecesario si D-01 CSRF global en e2e

</deferred>

---

*Phase: 11-flujos-e2e-criticos*
*Context gathered: 2026-05-20*
