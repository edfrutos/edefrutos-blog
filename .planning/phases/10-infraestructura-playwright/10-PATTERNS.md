# Phase 10: Infraestructura Playwright — Pattern Map

**Mapped:** 2026-05-20

## Analog Files

| New file | Closest analog | Pattern to reuse |
|----------|--------------|------------------|
| `tests/e2e/conftest.py` | `tests/conftest.py` | `create_app('testing')`, `ADMIN_USERNAME`/`ADMIN_PASSWORD`, `admin_user` approval |
| `pytest.ini` (markers) | `pytest.ini` existente | Extender sin romper `testpaths = tests` |
| `requirements.txt` (deps) | bloque Testing líneas 36–39 | Comentario `# E2E` + versiones mínimas |
| README E2E section | `README.md` § Tests | Misma voz; comandos con `.venv/bin/` |

## Code excerpts

**TestingConfig** — `config/config.py:65-71`

**Seed admin** — `app.py` `_seed_admin()` con `admin123`

**Blog redirect** — `views/main.py:25-28` (`/` → `main.blog`)

**Brand selector** — `templates/base.html:429` — `class="brand"` texto `✍️ EdeFrutos Blog`

**CI command** — `.github/workflows/tests.yml:30` — debe seguir verde sin Playwright browsers

## Integration points

- `tests/e2e/` bajo `testpaths = tests`
- No tocar `tests/integration/` ni `.github/workflows/` en fase 10
