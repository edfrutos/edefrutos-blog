# 10-01 SUMMARY — Infraestructura Playwright (TEST-10)

**Completed:** 2026-05-20
**Status:** Done

## Entregables

- `playwright>=1.49.0`, `pytest-playwright>=0.5.2` en `requirements.txt`
- `pytest.ini`: marcador `e2e`, `addopts = -ra -m "not e2e"`
- `tests/e2e/conftest.py`: `e2e_app`, `live_server`, `browser_context_args`, `admin_user`

## Verificación

- `pytest tests/ -q` → 57 passed (e2e excluido por addopts)
- `pytest tests/e2e/ --collect-only` sin `-m` → 1 caso con `[chromium]`

## Notas

- Ejecutar E2E requiere `-o addopts="-ra"` además de `-m e2e` (conflicto con addopts por defecto).
