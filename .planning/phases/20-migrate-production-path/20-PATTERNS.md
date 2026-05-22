# Phase 20 Patterns

**Phase:** 20 — Migrate production path
**Mapped:** 2026-05-22

## Summary

Flask-Migrate ya está cableado; el gap es **uso** (`create_all` vs `upgrade`) y **contenido** de migraciones (baseline incompleto). Patrones análogos en el repo: bootstrap v1.0 fase 02-02 (primera migración Alembic), `models/__init__.py` init pattern, `_seed_admin()` post-schema.

## Pattern Assignments

| File | Role | Analog | Notes |
|------|------|--------|-------|
| `app.py` | App factory + schema init | `app.py` `_seed_admin()` block | Reemplazar `db.create_all()` por helper condicional |
| `models/__init__.py` | Extension wiring | Sin cambios esperados | `migrate.init_app` ya presente |
| `migrations/versions/*.py` | Alembic revisions | `c49e63ce076f_*.py` | Squash a baseline full-schema |
| `migrations/env.py` | Alembic env | Existente | No modificar salvo bug |
| `DEPLOY.md` §7 | Ops docs | Manual ALTER blocks | Reemplazar por `flask db upgrade` |
| `.env.example` | Env template | `DATABASE_URL` block | Añadir `FLASK_APP=app.py` |
| `tests/conftest.py` | Test fixtures | Module-scoped `app` | Debe seguir pasando con `TESTING` + create_all |

## Reference: Current Schema Init (app.py)

```python
with app.app_context():
    db.create_all()
    _seed_admin()
```

## Target: Schema Init

```python
def _init_database(app: Flask) -> None:
    """Aplica migraciones en dev/prod; create_all solo en tests."""
    if app.config.get('TESTING'):
        db.create_all()
    else:
        from flask_migrate import upgrade
        upgrade()

with app.app_context():
    _init_database(app)
    _seed_admin()
```

## Reference: Migrate Wiring (models/__init__.py)

```python
from flask_migrate import Migrate
db = SQLAlchemy()
migrate = Migrate()

def init_db(app: Flask) -> SQLAlchemy:
    db.init_app(app)
    migrate.init_app(app, db)
    from . import post, user
    return db
```

## Test Pattern

- `create_app('testing')` → `TestingConfig.TESTING=True` → `create_all()` path
- Integración existente: `tests/conftest.py` module fixtures, no cambios requeridos si TESTING path intacto

## Nueva comprobación (opcional en plan)

Comprobación de integración verificando que `_init_database` llama `upgrade` cuando `TESTING=False` (mock `flask_migrate.upgrade`).

---
*Pattern mapping complete*
