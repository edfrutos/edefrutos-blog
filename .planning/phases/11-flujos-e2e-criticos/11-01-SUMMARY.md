# 11-01 SUMMARY — conftest CSRF + helpers + login E2E (TEST-12)

**Completed:** 2026-05-21
**Status:** Done

## Entregables

- `tests/e2e/conftest.py`: `WTF_CSRF_ENABLED=True`, `clear_rate_limits`, `mail_capture`, `logged_in_page`
- `tests/e2e/helpers.py`: `extract_csrf_token` (paridad integración)
- `tests/e2e/test_login_admin.py`: login admin → `/blog`, enlace «Posts»

## Verificación

- `pytest -o addopts="-ra" -m e2e tests/e2e/test_login_admin.py -q` → passed
- `pytest tests/ -q` → 56 passed (e2e excluido)

## Notas

- El formulario de login ya incluye `csrf_token` en un input hidden; no hace falta `fill()` en Playwright (falla por visibilidad). El navegador envía el token al hacer submit.
