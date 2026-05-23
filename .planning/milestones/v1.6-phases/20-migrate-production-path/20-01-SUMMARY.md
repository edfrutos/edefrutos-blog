# Phase 20 Plan 01 Summary

**One-liner:** Schema dev/prod vía Alembic upgrade con baseline users+posts; tests y docs migrate actualizados.

**Completed:** 2026-05-22

## Deliverables

- `migrations/versions/f20baseline001_baseline_users_and_posts.py` — baseline CREATE users/posts (reemplaza `c49e63ce076f`)
- `app.py` — `_init_database()` usa `upgrade()` salvo `app.testing` (pytest)
- `tests/integration/test_db_migrate.py` — greenfield upgrade, seed admin, mock upgrade path
- `DEPLOY.md` §7 — `flask db upgrade` + brownfield `stamp head`
- `README.md` — sección Migraciones + troubleshooting alembic
- `.env.example` — `FLASK_APP=app.py`

## Requirements

| ID | Status |
|----|--------|
| INFRA-01 | ✓ upgrade en dev/prod |
| INFRA-01b | ✓ baseline from scratch verificado |

## Verification

- pytest: 86 passed (sin e2e)
- pyright: 0 errors

## Decisions

- Flask resuelve `sqlite:///app.db` → `instance/app.db`; documentado en README
- `app.testing` en lugar de `config.get('TESTING')` (Pyright strict)
- Brownfield local: `instance/app.db` stamped a `f20baseline001`

## Commits

- feat(20-01): baseline migration + _init_database upgrade path
- docs(20-01): DEPLOY/README migrate docs

---
*Phase 20 plan 01 complete*
