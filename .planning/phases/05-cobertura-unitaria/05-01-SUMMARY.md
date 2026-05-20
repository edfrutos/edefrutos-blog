# 05-01 SUMMARY — Tests unitarios models (TEST-04)

**Completed:** 2026-05-20  
**Status:** Done

## Entregables

- `tests/unit/conftest.py` (function-scoped, `admin_user` → id)
- `tests/unit/models/test_user.py` (8 tests)
- `tests/unit/models/test_post.py` (6 tests)
- Fix `User.verify_reset_token` para datetimes naive de SQLite

## Verificación

- `pytest tests/unit/models/ -v` — 14 passed
