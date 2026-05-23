# Phase 21 Research: PostgreSQL Readiness

**Researched:** 2026-05-22
**Phase:** 21 — PostgreSQL readiness
**Requirements:** INFRA-02, INFRA-02b

## Current State

| Component | Estado |
|-----------|--------|
| `config/config.py` | `DATABASE_URL` normaliza `postgres://` → `postgresql://` |
| Driver PG | **No** en `requirements.txt` (falta `psycopg`) |
| Producción actual | MariaDB + PyMySQL (`mysql+pymysql://`) en DEPLOY.md |
| Tests default | SQLite `:memory:` vía `TestingConfig` |
| CI | `.github/workflows/tests.yml` — solo pytest SQLite |
| Phase 20 | `upgrade()` en dev/prod; baseline Alembic portable |

## Goal

Validar que la app + migraciones + integración HTTP funcionan en **PostgreSQL 16** sin romper el camino SQLite por defecto.

## Recommended Approach

### 1. Driver

Añadir `psycopg[binary]>=3.2` a `requirements.txt` (SQLAlchemy 2 + Flask-SQLAlchemy 3 compatible).

### 2. Pytest marker `postgresql`

- Registrar en `pytest.ini`: `postgresql: requires TEST_DATABASE_URL (PostgreSQL)`
- Excluir del run por defecto: `addopts = -ra -m "not e2e and not postgresql"`
- CI job dedicado: `pytest tests/ -m postgresql`

### 3. Fixture PG (`tests/helpers/pg_app.py`)

Factory `create_pg_app(database_url: str) -> Flask`:

1. `TestingConfig` (CSRF off, mail sin SMTP real)
2. Override `SQLALCHEMY_DATABASE_URI`
3. `app.testing = False` → ruta `upgrade()` (valida migraciones en PG)
4. `init_db(app)` + `upgrade()` + `_seed_admin()`

No usar `create_app('testing')` completo (evita `:memory:` fijo y doble init).

### 4. Tests marcados

Nuevo `tests/integration/test_postgresql.py`:

| Test | Valida |
|------|--------|
| `test_pg_upgrade_creates_users_posts` | INFRA-02 schema |
| `test_pg_health_select_one` | Conectividad ORM |
| `test_pg_login_admin` | Auth + seed en PG |
| `test_pg_contact_csrf` | POST form en PG (mock mail) |

Skip automático si `TEST_DATABASE_URL` no está definida.

### 5. CI — job paralelo

`.github/workflows/postgresql.yml`:

- Service `postgres:16` con healthcheck
- `TEST_DATABASE_URL=postgresql+psycopg://pgci:pgci@localhost:5432/flaskblog_ci`
- `pytest tests/ -m postgresql -q`

Job `tests.yml` sin cambios (SQLite gate 70%).

### 6. Documentación (INFRA-02b)

DEPLOY.md:

- Sección **PostgreSQL (alternativa)** con `DATABASE_URL=postgresql+psycopg://...`
- Apéndice **Migración SQLite → PostgreSQL** (export SQL dump / pgloader / manual)
- Nota: MariaDB sigue documentado para Plesk actual; PG es camino validado para escala

`.env.example`: ejemplo PG + `TEST_DATABASE_URL` comentado para dev local.

## Pitfalls

| Riesgo | Mitigación |
|--------|------------|
| PG tests en run default | Marker excluido en `addopts` |
| Boolean SQLite vs PG | Baseline usa tipos SQLAlchemy portables (phase 20) |
| Engine bind stale | Factory fresh Flask app por módulo pytest |
| CI sin psycopg | Añadir a requirements.txt |

## Out of Scope

- Migrar producción Plesk de MariaDB a PG (solo validación + docs)
- Cambiar default dev de SQLite a PG

---
*Phase 21 research complete*
