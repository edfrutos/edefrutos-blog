# Phase 10: Infraestructura Playwright — Research

**Researched:** 2026-05-20
**Domain:** Playwright Python + pytest-playwright + Flask app factory
**Confidence:** HIGH

## Summary

La fase 10 añade la capa browser sobre la base pytest ya establecida (fases 4–6). El proyecto usa `create_app('testing')` con SQLite `:memory:`, seed `admin`/`admin123`, y CI que ejecuta `pytest tests/` con cobertura. Playwright debe vivir en `tests/e2e/` sin romper ese gate: marcador `e2e` + `addopts -m "not e2e"` en `pytest.ini` garantiza que el workflow actual no instale browsers ni ejecute suites lentas hasta la fase 12.

**Recomendación principal:** `playwright` + `pytest-playwright`; fixture session-scoped que arranca `werkzeug.serving.make_server` en thread con puerto 0; `pytestmark = pytest.mark.e2e` en `tests/e2e/conftest.py`; `browser_context_args` inyecta `base_url`; smoke en `/` → redirect a `/blog` con aserción en `.brand` o título "EdeFrutos Blog".

<user_constraints>
## User Constraints (from CONTEXT.md)

- `tests/e2e/` separado; no mezclar con `tests/conftest.py` raíz
- Marcador `e2e`; pytest por defecto excluye browser
- Solo Chromium; sin CI en esta fase
- `create_app('testing')`; servidor efímero en thread; no puerto 5003
- Smoke home sin login; fixture `admin_user` preparada para fase 11
- README con install Chromium y comando suite E2E
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| TEST-10 | Playwright + pytest-playwright, `tests/e2e/`, docs, smoke local | Stack, fixtures, pytest.ini, CI isolation |
</phase_requirements>

## Standard Stack

| Library | Version (mín.) | Purpose |
|---------|----------------|---------|
| playwright | 1.49.0 | Browser automation |
| pytest-playwright | 0.5.2 | Fixtures `page`, `browser`, `base_url` integration |

**Install browsers:** `playwright install chromium` (documentar en README).

## Architecture: Flask + live server + Playwright

```
pytest (session)
  └── fixture app = create_app('testing')
  └── fixture live_server → make_server(127.0.0.1, 0) + thread daemon
  └── fixture browser_context_args → base_url = live_server
  └── fixture page (pytest-playwright) → navigates relative URLs
```

**Por qué thread + puerto efímero:** Mismo proceso que pytest → misma app en memoria que HTTP tests; evita carreras con dev en 5003; CI no necesita servidor externo.

**Alternativa descartada:** `pytest-flask` `live_server` — orientado a requests HTTP del plugin, no a Playwright `page.goto`.

**Alternativa descartada:** Subproceso `flask run` — más frágil (env, puerto, teardown).

## pytest.ini

```ini
markers =
    e2e: browser end-to-end suite (slow)
addopts = -ra -m "not e2e"
```

- CI `pytest tests/` hereda `addopts` → no ejecuta e2e
- Local E2E: `pytest tests/e2e/ -m e2e` o `pytest -m e2e tests/e2e/`

**pytestmark en `tests/e2e/conftest.py`:** Aplica `e2e` a todo el árbol sin olvidar decoradores por archivo.

## Smoke assertion (post-redirect)

- `GET /` → 302 → `/blog`
- Aserción estable: `page.get_by_role("link", name="✍️ EdeFrutos Blog")` visible, o `expect(page).to_have_title(re.compile("Blog"))` tras redirect
- Evitar depender de posts en BD (puede estar vacío)

## Pitfalls

| Pitfall | Prevention |
|---------|------------|
| E2E corre en CI sin browsers | `pytestmark e2e` + `-m "not e2e"` en addopts |
| Importar fixtures module-scoped de `tests/conftest.py` | Duplicar constantes admin en `tests/e2e/conftest.py` |
| Servidor no se apaga | `server.shutdown()` en fixture teardown |
| Flaky por timing | `expect(locator).to_be_visible()` con timeout default Playwright |

## CI note (fase 12, no fase 10)

`.github/workflows/tests.yml` no se modifica. Verificar localmente que `pytest tests/ -q` sigue pasando sin instalar Chromium.

---
*Research for Phase 10 — TEST-10*
