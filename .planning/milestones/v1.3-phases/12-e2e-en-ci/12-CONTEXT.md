# Phase 12: E2E en CI — Context

**Requirement:** TEST-13

## Objetivo

Job GitHub Actions paralelo a `tests.yml` y `type-check.yml` que ejecuta la suite Playwright headless en cada push/PR a `main`.

## Decisiones

- **D-01:** Workflow dedicado `.github/workflows/e2e.yml` (no fusionar con pytest ni Pyright)
- **D-02:** Python 3.11, `pip install -r requirements.txt`, `playwright install --with-deps chromium`
- **D-03:** Comando CI: `pytest -o addopts="-ra" -m e2e tests/e2e/ -q` (mismo que local)
- **D-04:** `timeout-minutes: 10` en el job
- **D-05:** README: enlace al workflow y nota de reproducción local (sin badge si owner/repo incierto)

## Fuera de alcance

- Multi-navegador, matrix Python, secrets SMTP, sustituir `tests.yml`

## Referencias

- `.github/workflows/tests.yml`, `type-check.yml`
- `README.md` § E2E (Playwright)
- Fases 10–11: infra + flujos (4 casos E2E)
