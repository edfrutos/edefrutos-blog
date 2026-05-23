# Phase 21 Patterns

**Phase:** 21 — PostgreSQL readiness
**Mapped:** 2026-05-22

## Pattern Assignments

| File | Role | Analog | Notes |
|------|------|--------|-------|
| `tests/helpers/pg_app.py` | PG app factory | `tests/integration/test_db_migrate.py` greenfield setup | TestingConfig + upgrade + seed |
| `tests/integration/test_postgresql.py` | PG integration | `tests/integration/test_health.py` | Marker `postgresql` |
| `tests/integration/conftest.py` | Integration fixtures | `csrf_app` pattern | Optional `pg_app` fixture import |
| `pytest.ini` | Marker + addopts | `e2e` marker pattern | Excluir postgresql por defecto |
| `.github/workflows/postgresql.yml` | CI job | `tests.yml` | Service container PG 16 |
| `requirements.txt` | psycopg driver | Flask-SQLAlchemy deps | `psycopg[binary]>=3.2` |
| `DEPLOY.md` | Ops docs | §7 migrate (phase 20) | PG URL + migration appendix |
| `.env.example` | Env template | `DATABASE_URL` block | TEST_DATABASE_URL |

## Reference: Phase 20 PG-ready migrate verify

```python
app = Flask(__name__)
app.config.from_object(DevelopmentConfig)
app.config["SQLALCHEMY_DATABASE_URI"] = uri
init_db(app)
with app.app_context():
    upgrade()
```

## Target: PG app factory

```python
def create_pg_app(database_url: str) -> Flask:
    app = Flask(__name__)
    app.config.from_object(TestingConfig)
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.testing = False
    init_db(app)
    with app.app_context():
        upgrade()
        _seed_admin()
    return app
```

## Reference: pytest marker (pytest.ini)

```ini
markers =
    e2e: browser end-to-end suite (slow)
    postgresql: integration against PostgreSQL (requires TEST_DATABASE_URL)
addopts = -ra -m "not e2e and not postgresql"
```

## Reference: CI service (GitHub Actions)

```yaml
services:
  postgres:
    image: postgres:16
    env:
      POSTGRES_USER: pgci
      POSTGRES_PASSWORD: pgci
      POSTGRES_DB: flaskblog_ci
    ports:
      - 5432:5432
env:
  TEST_DATABASE_URL: postgresql+psycopg://pgci:pgci@localhost:5432/flaskblog_ci
```

## Skip pattern

```python
@pytest.fixture(scope="module")
def pg_app():
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL not set")
    return create_pg_app(url)
```

---
*Pattern mapping complete*
