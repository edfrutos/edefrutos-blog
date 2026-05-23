# Phase 20 Research: Migrate Production Path

**Researched:** 2026-05-22
**Phase:** 20 — Migrate production path
**Requirements:** INFRA-01, INFRA-01b

## Current State

| Component | Estado |
|-----------|--------|
| `Flask-Migrate` | Instalado (`requirements.txt`), `migrate.init_app(app, db)` en `models/__init__.py` |
| `migrations/` | Existe (`env.py`, `alembic.ini`, una revisión `c49e63ce076f`) |
| `app.py` | Llama `db.create_all()` en **todos** los entornos (línea 122) |
| Revisión existente | Solo `ALTER TABLE` (añade `featured_image_url`, índice `reset_token`) — **asume tablas ya creadas** |
| `DEPLOY.md` §7 | Documenta init vía `create_app('production')` + ALTER manual para columnas nuevas |
| `TestingConfig` | SQLite `:memory:`; tests dependen de `create_all()` + `_seed_admin()` |

## Problem

1. **Greenfield `flask db upgrade` falla:** la única migración no crea `users` ni `posts`.
2. **Brownfield drift:** producción puede tener schema creado por `create_all()` + ALTER manuales; migraciones no reflejan baseline completo.
3. **Doble camino:** operadores no saben si usar migrate o create_all.

## Recommended Approach

### 1. Baseline migration (squash)

Generar revisión inicial autogenerada desde modelos actuales (`User`, `Post`) que cree ambas tablas con **todas** las columnas actuales.

- Reemplazar o encadenar `c49e63ce076f`: si el baseline incluye `featured_image_url` e índice `reset_token`, la revisión antigua es redundante → **eliminar** `c49e63ce076f` y dejar un solo archivo baseline con `down_revision = None`.
- Verificar con BD SQLite vacía: `flask db upgrade` crea schema completo.

### 2. Programmatic upgrade en app factory

Extraer helper `_init_database(app)` en `app.py`:

```python
def _init_database(app: Flask) -> None:
    if app.config.get('TESTING'):
        db.create_all()  # :memory: — evita fricción Alembic en pytest module scope
    else:
        from flask_migrate import upgrade
        upgrade()
```

Invocar dentro del `with app.app_context():` existente, **antes** de `_seed_admin()`.

**INFRA-01:** producción y desarrollo usan `upgrade()`; testing mantiene `create_all()` (documentado en plan).

### 3. Brownfield stamp path

Documentar en DEPLOY.md para instalaciones existentes cuyo schema ya coincide:

```bash
flask db stamp head   # marcar revisión sin re-ejecutar DDL
flask db upgrade      # solo migraciones futuras
```

### 4. CLI / FLASK_APP

No hay `FLASK_APP` en repo. Añadir a `.env.example`:

```
FLASK_APP=app.py
```

Documentar comandos:

```bash
export FLASK_APP=app.py
flask db migrate -m "descripción"
flask db upgrade
```

## Pitfalls

| Riesgo | Mitigación |
|--------|------------|
| Squash rompe historial Alembic en prod | Documentar `stamp head` + backup antes de deploy |
| `:memory:` + migrate en tests | Mantener `create_all()` solo en `TESTING` |
| MariaDB vs SQLite tipos | Revisar autogenerate; usar tipos SQLAlchemy portables (`String`, `Text`) |
| `_seed_admin` antes de tablas | Orden: upgrade → seed |

## Validation Commands

```bash
# Greenfield
rm -f instance/_migrate_smoke.db
DATABASE_URL=sqlite:///instance/_migrate_smoke.db FLASK_APP=app.py flask db upgrade
python -c "from app import create_app; app=create_app('development'); ..."

# Regression
.venv/bin/pytest tests/ -q --ignore=tests/e2e
.venv/bin/pyright
```

## Out of Scope (Phase 20)

- PostgreSQL CI (Phase 21)
- Cambiar motor MariaDB→PostgreSQL en DEPLOY (Phase 21)

---
*Phase 20 research complete*
