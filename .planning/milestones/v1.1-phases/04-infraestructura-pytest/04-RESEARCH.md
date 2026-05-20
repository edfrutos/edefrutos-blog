# Phase 4: Infraestructura pytest — Research

**Researched:** 2026-05-20  
**Domain:** pytest + Flask application factory + migración de suite funcional  
**Confidence:** HIGH

## Summary

La fase 4 introduce la infraestructura estándar de testing que el proyecto aún no tiene: `pytest`, directorio `tests/` con `conftest.py`, fixtures reutilizables y migración de `test_functional.py` sin perder los 31 checks actuales. El código ya dispone de `TestingConfig` (SQLite `:memory:`, `WTF_CSRF_ENABLED=False`) y `_seed_admin()` en `create_app()`, pero la suite existente **no los usa**: ejecuta `create_app('development')` contra `instance/app.db`, desactiva CSRF manualmente y usa la contraseña `LOCAL-DEV-PASSWORD` (BD persistente local), no `admin123` del seed.

La migración debe unificar en `create_app('testing')`, compensar el bug de `_seed_admin()` (`is_approved=False` impide login en BD fresca) y preservar el flujo secuencial con sesión compartida (login → CRUD → logout). Flask-SQLAlchemy 3.x configura automáticamente `StaticPool` para SQLite en memoria, por lo que no hace falta hand-roll de pool en `TestingConfig` [CITED: https://flask-sqlalchemy.palletsprojects.com/en/stable/config/#default-driver-options].

**Primary recommendation:** Instalar `pytest`, `pytest-flask` y `pytest-cov`; definir fixtures en `tests/conftest.py` con `create_app('testing')`, fixture `admin_user` que aprueba al seed y credenciales `admin123`; migrar la batería a `tests/integration/test_functional.py` con fixture `client` module-scoped y clase de tests ordenada para mantener estado de sesión.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

#### Configuración de app en tests
- Usar `create_app('testing')` con `TestingConfig` (SQLite en memoria, CSRF desactivado) — no `development`
- Fixtures recrean app por ejecución o sesión según patrón pytest-flask recomendado en RESEARCH

#### Estructura de directorios
- `tests/conftest.py` — fixtures compartidas
- `tests/integration/` — batería migrada desde `test_functional.py`
- Mantener `test_functional.py` como wrapper deprecado o eliminar tras migración (decisión en plan)

#### Datos de prueba
- Reutilizar seed admin de `app.py` / credenciales documentadas en conftest
- Limpiar avatars/uploads de prueba como hace la suite actual

#### Dependencias
- Añadir `pytest` y plugins mínimos (`pytest-cov` puede entrar en fase 4 o 5 — preferir fase 4 si no aumenta alcance)

### Claude's Discretion

- División en 1–3 PLAN.md (setup, migración, verificación)
- Nombres exactos de módulos de tests y scope de fixture (function vs session)

### Deferred Ideas (OUT OF SCOPE)

- Tests unitarios nuevos (fase 5)
- CI pytest en PRs (fase 6)
- Cobertura ≥70%
- Mocks SMTP elaborados
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| TEST-01 | Proyecto usa pytest con `tests/` (unit + integration), `conftest.py` y fixtures reutilizables | Estructura `tests/conftest.py` + `tests/integration/`; fixtures `app`, `client`, `admin_user`, `db`; `pytest.ini` con `testpaths = tests` |
| TEST-02 | Suite funcional existente migrada o integrada sin perder cobertura actual (31 checks) | Inventario de 31 `check()` en `test_functional.py`; estrategia module-scoped + clase ordenada; credenciales y `is_approved` alineados con seed |
</phase_requirements>

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Descubrimiento y ejecución de tests | Dev tooling (pytest CLI) | — | pytest orquesta desde la raíz del repo |
| Configuración de app bajo prueba | API / Backend (`create_app`, `TestingConfig`) | Dev tooling (`conftest.py`) | La factory y config viven en `app.py` / `config/`; conftest solo invoca |
| Fixtures de BD y seed admin | API / Backend (`create_app` → `_seed_admin`) | Dev tooling (fixture `admin_user` compensa flags) | `db.create_all()` y seed ocurren en factory; conftest corrige gaps del seed |
| Peticiones HTTP en tests | API / Backend (`app.test_client()`) | Dev tooling (fixture `client`) | El cliente Werkzeug simula requests contra la app Flask |
| Limpieza de uploads en disco | File system (`static/uploads/`) | Dev tooling (fixture autouse) | Los tests de avatar escriben archivos reales; cleanup en fixture |
| CSRF en tests | API / Backend (`TestingConfig`, `CSRFProtect`) | — | Desactivado en testing; fase 6 habilitará tests CSRF explícitos |
| Reporte de cobertura | Dev tooling (`pytest-cov`) | — | Declarar en `requirements.txt`; uso intensivo en fase 5 |

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| pytest | 9.0.3 | Runner, fixtures, assertions | Estándar de facto en Python; Flask docs oficiales lo recomiendan [CITED: https://flask.palletsprojects.com/en/stable/testing/] |
| pytest-flask | 1.3.0 | Fixtures Flask (`client`, `live_server`, `@pytest.mark.options`) | Plugin oficial del ecosistema Flask para app factory [CITED: https://github.com/pytest-dev/pytest-flask] |
| pytest-cov | 7.1.0 | Plugin coverage.py | Requerido por criterio de éxito fase 4 (ROADMAP); base para TEST-06 en fase 5 |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| Pillow | ≥10.0.0 (ya en requirements) | Imágenes in-memory para uploads | Tests de `/admin/upload-image` y avatar |
| Flask-WTF | ≥1.3.0 (ya en requirements) | CSRF global | Desactivado vía `TestingConfig`; relevante en fase 6 |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| pytest-flask | Solo pytest + fixtures manuales (patrón Flask docs) | Válido y más ligero; pierde `@pytest.mark.options` y convenciones del plugin. **Recomendado pytest-flask** por alineación con app factory |
| pytest | unittest stdlib | unittest no integra tan bien fixtures compartidas ni descubrimiento en `tests/` |
| Migración a tests independientes | Clase module-scoped ordenada | Independientes requieren re-login por ejecución; más idiomatic pytest pero más trabajo en fase 4 |

**Installation:**

```bash
pip install "pytest>=8.0" "pytest-flask>=1.3.0" "pytest-cov>=6.0"
```

**Version verification:** [VERIFIED: PyPI via `pip index versions`, 2026-05-20] — pytest 9.0.3, pytest-flask 1.3.0, pytest-cov 7.1.0.

## Architecture Patterns

### System Architecture Diagram

```
Developer
    │
    ▼
pytest CLI  ──discover──►  tests/integration/test_*.py
    │                              │
    │                              │ uses fixtures
    ▼                              ▼
tests/conftest.py  ──create_app('testing')──►  app.py (factory)
    │                              │
    │                              ├──► TestingConfig (sqlite :memory:, CSRF off)
    │                              ├──► init_db() → db.create_all()
    │                              └──► _seed_admin() → User admin
    │
    ├── fixture app (module/function scope)
    ├── fixture client → app.test_client()
    ├── fixture admin_user → is_approved=True, credenciales admin123
    └── fixture clean_uploads (autouse) → static/uploads/avatars/
                │
                ▼
        HTTP requests (GET/POST multipart)
                │
                ▼
        views/* → models/* → SQLite :memory:
                │
                ▼
        assert status_code / JSON / filesystem
```

### Recommended Project Structure

```
edefrutos-blog/
├── pytest.ini                 # testpaths, addopts básicos
├── test_functional.py           # wrapper deprecado (opcional) → pytest tests/
├── tests/
│   ├── conftest.py            # app, client, admin_user, clean_uploads, constants
│   ├── unit/                  # vacío en fase 4; placeholder para fase 5
│   │   └── .gitkeep
│   └── integration/
│       └── test_functional.py # 31 checks migrados
└── requirements.txt           # bloque # Testing
```

### Pattern 1: App factory fixture (pytest-flask)

**What:** Fixture `app` que invoca `create_app('testing')` y expone contexto de aplicación.  
**When to use:** Todos los tests del proyecto.

```python
# Source: https://flask.palletsprojects.com/en/stable/testing/#fixtures
# Source: https://github.com/pytest-dev/pytest-flask/blob/master/docs/index.rst
import pytest
from app import create_app

@pytest.fixture(scope="module")
def app():
    application = create_app("testing")
    yield application

@pytest.fixture(scope="module")
def client(app):
    return app.test_client()
```

**Nota pytest-flask:** Si se define fixture `app`, el plugin también puede proveer `client` automáticamente [CITED: pytest-flask features.rst]. Definir `client` explícito en `conftest.py` permite controlar el scope (module vs function).

### Pattern 2: Admin seed + credenciales documentadas

**What:** Constantes y fixture que garantizan admin logueable tras `_seed_admin()`.  
**When to use:** Cualquier prueba que haga login como admin.

```python
# Credenciales alineadas con _seed_admin() en app.py [VERIFIED: codebase grep]
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

@pytest.fixture(scope="module")
def admin_user(app):
    """Aprueba al admin del seed — _seed_admin no pasa is_approved=True."""
    from models import db
    from models.user import User

    with app.app_context():
        user = User.query.filter_by(username=ADMIN_USERNAME).first()
        assert user is not None, "Seed admin missing"
        user.is_approved = True
        user.is_active = True
        db.session.commit()
        return user

@pytest.fixture(scope="module")
def logged_in_client(client, admin_user):
    """Login sin follow_redirects — la cookie debe persistir en el client."""
    response = client.post(
        "/auth/login",
        data={"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD},
    )
    assert response.status_code == 302
    return client
```

### Pattern 3: Migración de batería secuencial (preservar sesión)

**What:** Clase de tests con fixture `logged_in_client` module-scoped; métodos en orden de definición.  
**When to use:** Migración fase 4 sin reescribir flujo stateful.

```python
# pytest recoge métodos de clase en orden de definición [CITED: pytest docs — collection]
class TestFunctionalBattery:
    def test_01_public_pages(self, logged_in_client):
        for path in ["/blog", "/health", "/metrics", "/info", "/api/status", "/api/posts"]:
            r = logged_in_client.get(path)
            assert r.status_code == 200, f"GET {path}"

    def test_02_create_post(self, logged_in_client):
        r = logged_in_client.post("/admin/post/new", data={...}, follow_redirects=True)
        assert r.status_code == 200

    # ... resto de checks en orden lógico ...

    def test_N_logout_protection(self, logged_in_client):
        r = logged_in_client.get("/auth/logout", follow_redirects=True)
        assert r.status_code == 200
        assert logged_in_client.get("/admin/").status_code == 302
```

**Alternativa mínima (una sola prueba):** Una función `test_functional_battery(logged_in_client)` con los 31 asserts inline — máxima paridad con el script actual, mínimo riesgo de orden.

### Pattern 4: Limpieza de uploads

**What:** Fixture autouse que limpia `static/uploads/avatars/` antes/después de módulos integration.  
**When to use:** Tests que suben avatar o imagen.

```python
# Patrón actual test_functional.py líneas 23-28 [VERIFIED: codebase]
import os
import pytest

AVATARS_DIR = "static/uploads/avatars"

@pytest.fixture(autouse=True, scope="module")
def clean_avatar_uploads():
    _clean_avatars_dir()
    yield
    _clean_avatars_dir()

def _clean_avatars_dir():
    if os.path.exists(AVATARS_DIR):
        for f in os.listdir(AVATARS_DIR):
            if f != ".gitkeep":
                os.remove(os.path.join(AVATARS_DIR, f))
```

### Pattern 5: pytest.ini mínimo

```ini
# Source: convención Flask + pytest [CITED: flask.palletsprojects.com/en/stable/testing/]
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -ra
filterwarnings =
    ignore::DeprecationWarning
```

### Anti-Patterns to Avoid

- **`create_app('development')` en tests:** Usa BD persistente, depende de contraseña local y no es reproducible en CI.
- **`os.chdir('/Users/...')` con ruta absoluta:** Rompe en otras máquinas y CI [VERIFIED: test_functional.py línea 6].
- **Dividir la batería en tests function-scoped independientes sin re-login:** Fallará en rutas admin post-login.
- **Contraseña `LOCAL-DEV-PASSWORD` en tests migrados:** Solo válida en `instance/app.db` local; con `:memory:` usar `admin123`.
- **Asumir admin logueable tras `_seed_admin()` sin aprobar:** Login devuelve 200 con flash, no 302 [VERIFIED: views/auth.py + models/user.py `can_login`].

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Test runner custom con `check()` + `sys.exit` | Script imperativo en raíz | pytest + asserts | Descubrimiento, reporting, exit codes, plugins |
| Cliente HTTP de prueba | Wrapper requests/wsgi manual | `app.test_client()` / fixture pytest-flask | Werkzeug/Flask ya simulan cookies, multipart, redirects |
| SQLite :memory: pool | Engine SQLAlchemy custom | `TestingConfig` + defaults Flask-SQLAlchemy | FSA 3.x aplica StaticPool automáticamente en `:memory:` |
| Inventario de rutas a mano en CI | Script bash por endpoint | Migrar checks existentes a pytest | Ya hay 31 checks probados en `test_functional.py` |
| CSRF tokens caseros en fase 4 | Generador manual de tokens | `WTF_CSRF_ENABLED=False` en `TestingConfig` | Ya configurado; tests CSRF positivos van en fase 6 (TEST-07) |

**Key insight:** La suite actual ya es una buena especificación E2E; la fase 4 es refactor de infraestructura, no rediseño de qué probar.

## Inventario de checks a migrar (TEST-02)

Conteo verificado en `test_functional.py` [VERIFIED: codebase read, 2026-05-20]:

| # | Sección | Checks |
|---|---------|--------|
| 1 | Login admin → 302 | 1 |
| 2 | Páginas públicas (6 rutas + health email + /health/email + 3 auth redirect) | 11 |
| 3 | Panel admin autenticado (6 rutas) | 6 |
| 4 | Crear/publicar post | 1 |
| 5 | API posts ≥1 | 1 |
| 6 | Post detail por slug | 1 |
| 7 | Upload imagen editor | 1 |
| 8 | Profile avatar + archivo en disco | 2 |
| 9 | Delete avatar | 1 |
| 10 | Imagen inválida → 400 | 1 |
| 11 | 404 HTML + API | 2 |
| 12 | Logout + protección admin/profile | 3 |
| **Total** | | **31** |

**Discrepancia documental:** CONTEXT/TESTING.md mencionan ~29; ROADMAP y conteo real coinciden en **31**. Validar con `pytest -v` que se ejecutan 31 assertions o ítems pytest equivalentes.

## Common Pitfalls

### Pitfall 1: development vs testing config

**What goes wrong:** Tests pasan localmente contra `instance/app.db` pero fallan en CI con BD vacía o contraseña distinta.  
**Why it happens:** `test_functional.py` usa `create_app('development')` + overrides ad hoc.  
**How to avoid:** `create_app('testing')` exclusivamente; no mutar `app.config` post-factory salvo casos excepcionales vía `@pytest.mark.options`.  
**Warning signs:** Login 200 en lugar de 302; tests dependen de datos previos en disco.

### Pitfall 2: `_seed_admin` sin `is_approved=True`

**What goes wrong:** Login falla en BD fresca (`:memory:`) aunque password sea correcto.  
**Why it happens:** `_seed_admin()` no pasa `is_approved=True`; `User.create_user` default es `False` [VERIFIED: app.py:206-212, models/user.py:123].  
**How to avoid:** Fixture `admin_user` en conftest que aprueba al seed; opcionalmente corregir `_seed_admin` en plan separado (mejora de producción/dev).  
**Warning signs:** Flash "pendiente de aprobación"; status 200 en POST login.

### Pitfall 3: Contraseña admin inconsistente

**What goes wrong:** Migración copia `LOCAL-DEV-PASSWORD` del script actual; falla con seed `admin123`.  
**Why it happens:** BD de desarrollo tuvo contraseña cambiada manualmente.  
**How to avoid:** Constantes `ADMIN_PASSWORD = "admin123"` en conftest; documentar en README.  
**Warning signs:** `check_password` falla tras migrar a testing.

### Pitfall 4: Estado de sesión entre tests

**What goes wrong:** Tests admin fallan si se ejecutan sin login previo o tras logout en prueba anterior mal ordenada.  
**Why it happens:** La batería original es un solo bloque `with test_client()`.  
**How to avoid:** Module-scoped `logged_in_client` + clase ordenada, o una única prueba con todos los asserts.  
**Warning signs:** 302 inesperados en rutas admin; resultados dependen de `-k` o orden de ejecución.

### Pitfall 5: SESSION_COOKIE_SECURE en production config

**What goes wrong:** Si alguien ejecuta tests con `create_app('production')`, cookies seguras pueden no persistir en `app.test_client()` HTTP.  
**Why it happens:** `ProductionConfig.SESSION_COOKIE_SECURE = True` [VERIFIED: config/config.py:61-63].  
**How to avoid:** Locked decision: solo `testing`; nunca `production` en fixtures.  
**Warning signs:** Login aparentemente OK pero requests siguientes sin sesión.

### Pitfall 6: CSRF en fases posteriores

**What goes wrong:** Fase 6 (TEST-07) necesita verificar CSRF activo, pero `TestingConfig` lo desactiva globalmente.  
**Why it happens:** Diseño intencional para suite funcional actual [VERIFIED: config/config.py:70, fase 2 summary].  
**How to avoid:** Mantener CSRF off en fase 4; en fase 6 usar `@pytest.mark.options(WTF_CSRF_ENABLED=True)` en tests específicos o sub-fixture con override.  
**Warning signs:** Tests de contacto POST pasan sin token en fase 4 (esperado); fase 6 debe añadir tests dedicados.

### Pitfall 7: git-secrets en fixtures

**What goes wrong:** Pre-commit rechaza commits con cadenas tipo app-password.  
**Why it happens:** Hook `git-secrets` activo [VERIFIED: 04-PATTERNS.md].  
**How to avoid:** Usar `TestingConfig.ADMIN_EMAIL = 'contact-admin@localhost'` y credenciales de seed, no emails/contraseñas reales.  
**Warning signs:** Pre-commit failure al añadir fixtures.

### Pitfall 8: Escritura en filesystem real

**What goes wrong:** Avatares/imágenes de prueba contaminan `static/uploads/` entre ejecuciones.  
**Why it happens:** Uploads van a `UPLOAD_FOLDER` real, no temp dir.  
**How to avoid:** Fixture `clean_avatar_uploads` (patrón actual); considerar `tmp_path` override en fase 6 si se desea aislamiento total.  
**Warning signs:** Archivos huérfanos en avatars/ tras fallos de prueba.

## Code Examples

### conftest.py completo (recomendado)

```python
# Composición de patrones Flask + pytest-flask
# Sources: flask.palletsprojects.com/en/stable/testing/
#          github.com/pytest-dev/pytest-flask
import os
import pytest
from app import create_app

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"  # _seed_admin() en app.py
AVATARS_DIR = "static/uploads/avatars"


@pytest.fixture(scope="module")
def app():
    application = create_app("testing")
    yield application


@pytest.fixture(scope="module")
def client(app):
    return app.test_client()


@pytest.fixture(scope="module")
def admin_user(app):
    from models import db
    from models.user import User

    with app.app_context():
        user = User.query.filter_by(username=ADMIN_USERNAME).first()
        assert user is not None
        user.is_approved = True
        user.is_active = True
        db.session.commit()
        return user


@pytest.fixture(scope="module")
def logged_in_client(client, admin_user):
    resp = client.post(
        "/auth/login",
        data={"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD},
    )
    assert resp.status_code == 302
    return client


@pytest.fixture(autouse=True, scope="module")
def clean_avatar_uploads():
    _clean_avatars_dir()
    yield
    _clean_avatars_dir()


def _clean_avatars_dir():
    if os.path.exists(AVATARS_DIR):
        for name in os.listdir(AVATARS_DIR):
            if name != ".gitkeep":
                os.remove(os.path.join(AVATARS_DIR, name))
```

### Parametrizar rutas públicas (refactor opcional post-migración)

```python
# Source: pytest parametrize — https://docs.pytest.org/en/stable/how-to/parametrize.html
import pytest

PUBLIC_PATHS = ["/blog", "/health", "/metrics", "/info", "/api/status", "/api/posts"]

@pytest.mark.parametrize("path", PUBLIC_PATHS)
def test_public_get(logged_in_client, path):
    assert logged_in_client.get(path).status_code == 200
```

### Wrapper deprecado para test_functional.py (opcional)

```python
# Permite: python test_functional.py → delega a pytest
import sys
import pytest

if __name__ == "__main__":
    sys.exit(pytest.main(["tests/integration/test_functional.py", "-v"]))
```

### requirements.txt — bloque Testing

```text
# Testing
pytest>=8.0
pytest-flask>=1.3.0
pytest-cov>=6.0
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Script `test_functional.py` con `check()` | pytest + `tests/integration/` | Fase 4 (planned) | CI-ready, fixtures reutilizables fase 5–6 |
| `create_app('development')` + overrides | `create_app('testing')` | Fase 4 (locked) | BD aislada, reproducible |
| Sin pytest en requirements | pytest + pytest-flask + pytest-cov | Fase 4 | `pip install -r requirements.txt` basta en CI |
| CSRF off solo en script | CSRF off en `TestingConfig` | v1.0 fase 2 | Tests HTML pasan; fase 6 añade tests CSRF on |

**Deprecated/outdated:**
- `os.chdir` con path absoluto del desarrollador en tests
- Contraseña de BD local como credencial canónica de prueba
- `sys.exit` manual para exit code (pytest lo gestiona)

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Module-scoped fixtures son aceptables para la batería integration (no function-scoped) | Pattern 3 | Tests más acoplados; difícil paralelizar `-n` en fase 6 |
| A2 | Corregir `is_approved` en conftest es suficiente sin modificar `_seed_admin()` en app.py | Pattern 2 | Dev/prod seguirían con admin seed no aprobado hasta fix en app |
| A3 | Flask-SQLAlchemy 3.1.x aplica StaticPool a `:memory:` sin config extra | Pitfalls | Si falla persistencia entre requests, añadir `SQLALCHEMY_ENGINE_OPTIONS` |

## Open Questions

1. **¿Eliminar o mantener wrapper `test_functional.py`?**
   - What we know: CONTEXT deja decisión al plan.
   - What's unclear: Si README/scripts (`run_flask.sh`) referencian el script.
   - Recommendation: Wrapper mínimo con deprecation comment en fase 4; eliminar en fase 6 al añadir CI.

2. **¿Corregir `_seed_admin()` para incluir `is_approved=True`?**
   - What we know: Afecta dev/prod seed, no solo tests.
   - What's unclear: Si hay dependencia intencional de flujo de aprobación para admin inicial.
   - Recommendation: Fixture en conftest para fase 4; tarea opcional pequeña en app.py si el planner lo incluye como hardening.

3. **¿Scope function vs module para `app` fixture?**
   - What we know: Discreción del planner.
   - Recommendation: **module** para batería integration (performance + sesión); **function** para futuros unit tests fase 5.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | pytest, Flask | ✓ | 3.14.3 (dev) / 3.11 (Docker) | Usar `.venv` del proyecto |
| pytest | TEST-01 | ✓ | 8.3.3 (system) | `pip install -r requirements.txt` |
| pytest-flask | Fixtures Flask | ✗ (no instalado) | — | Instalar en fase 4 |
| pytest-cov | ROADMAP criterio 4 | ✗ (no instalado) | — | Instalar en fase 4 |
| Pillow | Upload tests | ✓ | en requirements.txt | — |
| SQLite | TestingConfig | ✓ | stdlib | — |

**Missing dependencies with no fallback:**
- pytest-flask, pytest-cov (hasta `pip install`)

**Missing dependencies with fallback:**
- Ninguno bloqueante tras instalar requirements

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|------------------|
| V2 Authentication | yes (tests login/logout) | Credenciales de seed documentadas; no contraseñas reales en repo |
| V3 Session Management | yes | Verificar 302 post-logout; evitar `production` config en tests |
| V4 Access Control | yes | Tests confirman admin routes 200 autenticado / 302 anónimo |
| V5 Input Validation | yes | Test imagen inválida → 400 |
| V6 Cryptography | no en fase 4 | bcrypt ya en app; no testear crypto custom |

### Known Threat Patterns for Flask + pytest

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Credenciales hardcodeadas en tests | Information Disclosure | Usar seed conocido `admin123`; git-secrets en pre-commit |
| CSRF desactivado en testing | Tampering | Aceptable fase 4; fase 6 añade tests con CSRF enabled |
| Tests contra BD de desarrollo | Tampering / Spoofing | Locked: `TestingConfig` :memory: |
| Uploads a directorio real | Tampering | Cleanup fixture; no servir uploads de prueba en prod |

## Sources

### Primary (HIGH confidence)
- `/pytest-dev/pytest-flask` (Context7) — fixtures `app`, `client`, `@pytest.mark.options`
- `/pallets/flask` (Context7) — testing tutorial, test_client, session
- https://flask.palletsprojects.com/en/stable/testing/ — fixtures, form data, redirects
- https://flask-sqlalchemy.palletsprojects.com/en/stable/config/#default-driver-options — StaticPool en `:memory:`
- Codebase: `test_functional.py`, `app.py`, `config/config.py`, `views/auth.py`, `models/user.py`

### Secondary (MEDIUM confidence)
- PyPI `pip index versions` — pytest 9.0.3, pytest-flask 1.3.0, pytest-cov 7.1.0 (2026-05-20)
- `.planning/phases/04-infraestructura-pytest/04-PATTERNS.md` — pattern map del repo

### Tertiary (LOW confidence)
- Ninguno usado como base de decisiones locked

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — verificado PyPI + docs Flask/pytest-flask
- Architecture: HIGH — basado en código existente y locked decisions CONTEXT
- Pitfalls: HIGH — verificados `_seed_admin`, credenciales, auth flow en codebase

**Research date:** 2026-05-20  
**Valid until:** 2026-06-20 (stack estable; revisar si pytest 10.x o Flask 4.x)
