# 06-01 SUMMARY — CSRF + login HTTP (TEST-07)

**Completed:** 2026-05-20  
**Status:** Done

## Entregables

- `tests/integration/conftest.py` — `csrf_app`/`csrf_client`, `extract_csrf_token`, `clear_rate_limits` autouse
- `tests/integration/test_auth_csrf.py` — 5 tests (400 sin token, login 302/200, API exempt, POST admin con CSRF)

## Verificación

- `pytest tests/integration/test_auth_csrf.py -v` — 5 passed
