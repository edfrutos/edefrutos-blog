# Phase 21 Summary — PostgreSQL Readiness

**Plan:** 21-01-PLAN.md  
**Completed:** 2026-05-22  
**Requirements:** INFRA-02 ✓, INFRA-02b ✓

## Delivered

| Artifact | Purpose |
|----------|---------|
| `psycopg[binary]>=3.2.0` | Driver PostgreSQL en requirements |
| `pytest.ini` marker `postgresql` | Opt-in; excluido del run default |
| `tests/helpers/pg_app.py` | `create_pg_app()` — rebind URI + `upgrade()` + seed |
| `tests/integration/test_postgresql.py` | 3 smoke tests (schema, health, login) |
| `.github/workflows/postgresql.yml` | CI job PG 16 con service container |
| `DEPLOY.md` §14–15 | PostgreSQL alternativa + migración SQLite→PG |
| `.env.example` | `postgresql+psycopg://` + `TEST_DATABASE_URL` |
| `README.md` | Subsección PG opt-in + 4º workflow CI |

## Verification

| Check | Result |
|-------|--------|
| `pytest tests/` (default SQLite) | 86 passed, 7 deselected |
| Coverage gate 70% | 83.96% |
| `pyright` | 0 errors |
| `pytest -m postgresql` (Docker PG 16) | 3 passed |

## Notes

- `create_pg_app` usa `create_app('testing')` completo, dispose engine, rebind URI y `upgrade()` — evita duplicar registro de blueprints.
- MariaDB sigue como camino documentado para Plesk; PG es alternativa validada.
- PG local: `TEST_DATABASE_URL=postgresql+psycopg://pgci:pgci@localhost:5433/flaskblog_ci pytest -m postgresql`.

---
*Phase 21 complete*
