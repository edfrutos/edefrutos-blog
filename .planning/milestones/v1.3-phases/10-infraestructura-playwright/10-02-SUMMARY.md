# 10-02 SUMMARY — Smoke E2E + README (TEST-10)

**Completed:** 2026-05-20
**Status:** Done

## Entregables

- `tests/e2e/test_smoke_home.py` — redirect `/` → `/blog`, brand visible
- README § E2E (Playwright) con install chromium y comando documentado

## Verificación

- `playwright install chromium`
- `pytest -o addopts="-ra" -m e2e tests/e2e/ -q` → 1 passed
