# 04-01 SUMMARY — Infraestructura pytest (TEST-01)

**Completed:** 2026-05-20  
**Status:** Done

## Entregables

- `pytest`, `pytest-flask`, `pytest-cov` en `requirements.txt`
- `pytest.ini` con `testpaths = tests`
- `tests/conftest.py` con fixtures module-scoped
- `_seed_admin()` con `is_approved=True` e `is_active=True`

## Verificación

- `pytest --collect-only` sin errores de import
- `pytest --fixtures` lista `logged_in_client`
