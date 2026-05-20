# 04-02 SUMMARY — Migración batería funcional (TEST-02)

**Completed:** 2026-05-20  
**Status:** Done

## Entregables

- `tests/integration/test_functional.py` — 12 tests pytest, 31 checks equivalentes
- `test_functional.py` — wrapper deprecado → `pytest.main`
- README — sección Tests (pytest)

## Verificación

- `pytest tests/integration/test_functional.py -v` → 12 passed
- `python test_functional.py` → redirige a pytest, 12 passed
