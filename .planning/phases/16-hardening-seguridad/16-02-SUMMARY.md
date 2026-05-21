# 16-02 SUMMARY — Tests SEC-01b

**Completed:** 2026-05-21
**Status:** Done

## Entregables

- `tests/unit/utils/test_url_safe.py` — 4 tests, paths válidos/inválidos
- `tests/integration/test_auth_redirect.py` — externo → `/blog`; interno `/admin` → `/admin`

## Verificación

- `pyright` → 0 errors
- `pytest tests/ -q` → 65 passed

## Notas

- Dominio ficticio `attacker.example` en tests
- SEC-01b cubierto por integración HTTP con CSRF
