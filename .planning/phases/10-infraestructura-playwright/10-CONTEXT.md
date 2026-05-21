# Phase 10: Infraestructura Playwright — Context

**Gathered:** 2026-05-20
**Status:** Ready for planning
**Mode:** auto (`/gsd-discuss-phase 10 n`)

<domain>
## Phase Boundary

Entregar la base para pruebas en navegador real: dependencias Playwright, directorio `tests/e2e/`, servidor de prueba arrancado automáticamente, y un smoke que abre la home.

**Fuera de alcance en esta fase:** flujos login/post/contacto (fase 11 / TEST-12), workflow CI (fase 12 / TEST-13), multi-navegador, visual regression, sustituir tests HTTP existentes.

</domain>

<decisions>
## Implementation Decisions

### Organización de la suite
- **D-01:** Directorio dedicado `tests/e2e/` con `conftest.py` propio; no mezclar fixtures browser con `tests/conftest.py` raíz
- **D-02:** Marcador pytest `e2e` registrado en `pytest.ini`; la batería habitual (unit + integration) excluye `e2e` por defecto vía `addopts` (`-m "not e2e"`); documentar comando explícito para ejecutar solo browser tests

### Stack y browsers
- **D-03:** Dependencias: `playwright` + `pytest-playwright` en `requirements.txt` con versiones mínimas fijadas (alinear con pytest ≥8 ya presente)
- **D-04:** Solo **Chromium** en v1.3; sin Firefox/WebKit ni matrix en CI (fase 12)

### Ciclo de vida de la app bajo prueba
- **D-05:** Reutilizar `create_app('testing')` — misma `TestingConfig` que pytest HTTP (SQLite `:memory:`, CSRF off en fase 10)
- **D-06:** Servidor Werkzeug en **thread** session-scoped (`make_server` en `127.0.0.1` con puerto **ephemeral**); exponer URL como fixture `live_server_url` / integración con `base_url` de pytest-playwright — **no** depender del dev server en 5003 ni de `flask run` manual
- **D-07:** Fixture `admin_user` equivalente a `tests/conftest.py` (aprobar seed) disponible en `tests/e2e/conftest.py` para fases posteriores; fase 10 solo necesita smoke sin login

### Prueba smoke (alcance fase 10)
- **D-08:** Un caso mínimo: `page.goto("/")` y aserción visible (título de página, heading del blog, o texto estable del layout) — sin autenticación
- **D-09:** Headless por defecto; flag/documentación para `--headed` en depuración local

### Documentación
- **D-10:** README: subsección **E2E (Playwright)** con `pip install -r requirements.txt`, instalación de Chromium, y comando para correr la suite bajo `tests/e2e/` (sin duplicar la sección pytest existente)
- **D-11:** Credenciales canónicas documentadas: `admin` / `admin123` (mismas constantes que `tests/conftest.py`) — para uso en fase 11

### Claude's Discretion
- Versiones exactas de paquetes Playwright y nombres de fixtures (`live_server` vs `base_url` plugin)
- Si conviene `playwright.config` auxiliar o solo pytest.ini + conftest
- Detalle del smoke assertion (selector exacto tras leer templates)

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Milestone y requisitos
- `.planning/ROADMAP.md` — Phase 10 success criteria
- `.planning/REQUIREMENTS.md` — TEST-10
- `.planning/PROJECT.md` — constraints CI, puerto dev 5003 vs servidor efímero E2E

### Patrones pytest existentes (reutilizar, no reinventar)
- `tests/conftest.py` — `create_app('testing')`, `ADMIN_USERNAME`/`ADMIN_PASSWORD`, fixtures module-scoped
- `tests/integration/conftest.py` — patrón CSRF + `extract_csrf_token` (referencia para fase 11, no implementar en fase 10)
- `config/config.py` — `TestingConfig`
- `app.py` — `create_app`, `_seed_admin`
- `pytest.ini` — extender con markers/addopts

### Referencia histórica
- `.planning/milestones/v1.1-phases/04-infraestructura-pytest/04-CONTEXT.md` — decisión previa `create_app('testing')`
- `.planning/milestones/v1.1-phases/06-integracion-y-ci/06-CONTEXT.md` — TEST-10 explícitamente fuera de fase 6

### Documentación externa (consultar en plan/research)
- https://playwright.dev/python/docs/intro
- https://playwright.dev/python/docs/intro — integración con pytest (plugin pytest-playwright)
</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `tests/conftest.py`: constantes admin, patrón `create_app('testing')`, fixture `logged_in_client` (HTTP) — referencia para credenciales, no importar fixtures module-scoped en e2e sin cuidado
- `tests/integration/conftest.py`: `extract_csrf_token()` — necesario en fase 11 para contacto con CSRF real en browser
- `pytest.ini`: añadir markers sin romper `testpaths = tests`

### Established Patterns
- Testing siempre con `TestingConfig` + seed `admin`/`admin123`
- Integración HTTP usa CSRF on en subcarpeta; E2E fase 10 mantiene CSRF off (smoke público); fase 11 activará CSRF en browser para contacto
- git-secrets en pre-commit: evitar cadenas que disparen hooks en PLAN/CONTEXT (preferir “suite bajo tests/e2e/” sin patrones prohibidos)

### Integration Points
- Nuevo árbol `tests/e2e/` colgando de `testpaths`
- Servidor thread-local antes de fixtures `page` de pytest-playwright
- CI existente (`.github/workflows/tests.yml`) **sin cambios** en fase 10

</code_context>

<specifics>
## Specific Ideas

- Priorizar estabilidad y separación clara: `pytest` rápido en CI actual; E2E opt-in local hasta fase 12
- Puerto dev documentado 5003 es irrelevante para E2E — servidor efímero evita conflictos con sesiones de desarrollo del usuario

</specifics>

<deferred>
## Deferred Ideas

- Login E2E, crear post, contacto con CSRF → Phase 11 (TEST-12)
- Job GitHub Actions E2E → Phase 12 (TEST-13)
- Firefox/WebKit, visual snapshots, E2E contra staging remoto
- Mock SMTP en browser (evaluar en fase 11 junto con integración contacto)

</deferred>

---

*Phase: 10-infraestructura-playwright*
*Context gathered: 2026-05-20*
