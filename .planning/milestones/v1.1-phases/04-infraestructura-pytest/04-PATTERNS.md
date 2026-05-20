# Phase 4: Infraestructura pytest — Pattern Map

**Mapped:** 2026-05-20  
**Files analyzed:** 8 (nuevos/modificados en alcance de fase)  
**Analogs found:** 6 / 8

## Resumen ejecutivo

El proyecto **no tiene pytest ni `conftest.py`**. La única batería vive en `test_functional.py`: script imperativo con `check()`, un solo `test_client()` y sesión compartida. `TestingConfig` ya define SQLite en memoria y CSRF desactivado, pero la suite actual usa `create_app('development')` y overrides manuales. Los hooks de test existentes son: `_seed_admin()` en `create_app`, entradas en `.gitignore` para pytest/coverage, hook **git-secrets** en pre-commit, y `TestingConfig.ADMIN_EMAIL` ajustado para no disparar secretos.

**Decisión crítica para fixtures:** `_seed_admin()` no pasa `is_approved=True` (sí lo hace `create_admin.py`). Con BD en memoria el login fallará hasta que conftest apruebe al admin o alinee el seed.

---

## Tabla principal (archivos nuevos)

| Archivo nuevo | Analog más cercano | Patrón a reutilizar |
|---------------|-------------------|---------------------|
| `tests/conftest.py` | `test_functional.py` (setup app/client) + `create_admin.py` (app_context) + `config/config.py` (`TestingConfig`) | `create_app('testing')`; fixture `app` con `app.app_context()`; fixture `client` vía `app.test_client()`; constantes admin alineadas con `_seed_admin` / `create_admin.py`; helper limpieza avatars (líneas 23-28 de suite actual); **no** `os.chdir` con ruta absoluta |
| `tests/integration/test_functional.py` | `test_functional.py` (íntegro) | Migrar bloques secuenciales a funciones `test_*` o un módulo con fixture `client` module-scoped; conservar `check`→`assert` o asserts pytest; mismos `c.get`/`c.post`, Pillow+`BytesIO`, verificación filesystem |
| `requirements.txt` (añadir deps) | `requirements.txt` (bloques por dominio) | Añadir sección comentada `# Testing` con `pytest`, `pytest-cov` (opcional fase 4) siguiendo estilo de grupos existentes |
| `test_functional.py` (wrapper deprecado, opcional) | `test_functional.py` | `subprocess`/`pytest.main` o import mínimo que delegue a `pytest tests/integration` |
| `pytest.ini` (si se crea) | — (sin analog en repo) | Convención estándar: `testpaths = tests`, `python_files = test_*.py` |
| `tests/__init__.py`, `tests/integration/__init__.py` | Directorio `tests/` vacío | Paquetes vacíos o solo comentario; sin lógica |

---

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `tests/conftest.py` | hook/fixture provider | request-response | `test_functional.py` + `create_admin.py` | role-match |
| `tests/integration/test_functional.py` | test (integration) | request-response + file-I/O | `test_functional.py` | exact |
| `requirements.txt` | config | batch (install) | `requirements.txt` | exact |
| `test_functional.py` (wrapper) | test runner shim | batch | `test_functional.py` | exact |
| `pytest.ini` | config | — | — | none |
| `tests/**/__init__.py` | package marker | — | `tests/` (vacío) | partial |

---

## Pattern Assignments

### `tests/conftest.py` (hook, request-response)

**Analog primario:** `test_functional.py` (setup)  
**Analog secundario:** `create_admin.py` (contexto de app), `app.py` (`create_app`), `config/config.py` (`TestingConfig`)

**Imports pattern** (de `test_functional.py` líneas 5-9 + `create_admin.py` 13-18):

```5:9:test_functional.py
import sys, os, io, json
os.chdir('/Users/edefrutos/edefrutos-blog')

from app import create_app
from PIL import Image
```

```13:18:create_admin.py
from dotenv import load_dotenv
load_dotenv(override=True)

from app import create_app
from models import db
from models.user import User
```

**Reutilizar:** `from app import create_app`; opcional `load_dotenv(override=True)` si tests necesitan `.env`. **Evitar:** `os.chdir` con path absoluto del desarrollador — usar raíz del proyecto (`Path(__file__).resolve().parents[1]`) o confiar en que pytest se ejecuta desde la raíz.

**App factory pattern** (de `app.py` líneas 25-31, 88-91):

```25:31:app.py
def create_app(config_name: str | None = None) -> Flask:
    """Factory function para crear la aplicación Flask."""
    env_name = config_name or os.environ.get('FLASK_ENV', 'development')
    config_key = env_name if env_name in config_by_name else 'default'

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_key])
```

```88:91:app.py
    with app.app_context():
        db.create_all()
        _seed_admin()
```

**Config de tests** — usar `TestingConfig` (CONTEXT fase 4), no overrides ad hoc de development:

```65:77:config/config.py
class TestingConfig(Config):
    """Configuración para tests"""
    TESTING = True
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    ADMIN_EMAIL = 'contact-admin@localhost'

config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
```

**Patrón actual a sustituir** (no copiar tal cual):

```11:13:test_functional.py
app = create_app('development')  # development: sin SESSION_COOKIE_SECURE
app.config['TESTING'] = True
app.config['WTF_CSRF_ENABLED'] = False
```

**Fixture `client` pattern** (de `test_functional.py` línea 21):

```21:21:test_functional.py
with app.test_client() as c:
```

En conftest: `@pytest.fixture` que hace `with app.app_context(): yield app.test_client()` o retorna client dentro de contexto ya abierto por fixture `app`.

**Admin / seed pattern** — seed en factory (`app.py`):

```203:214:app.py
def _seed_admin() -> None:
    """Crea el usuario admin por defecto si no existe."""
    if not User.query.filter_by(username='admin').first():
        admin = User.create_user(
            username='admin',
            email='admin@example.com',
            password='admin123',
            first_name='Admin',
            is_admin=True,
        )
        db.session.add(admin)
        db.session.commit()
```

**Patrón correcto para admin logueable** (de `create_admin.py` — incluir flags que `_seed_admin` omite):

```101:112:create_admin.py
        admin = User.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name or None,
            last_name=last_name or None,
            is_admin=True,
            is_approved=True,
            is_active=True,
        )
        db.session.add(admin)
        db.session.commit()
```

**Credenciales:** documentar en conftest `ADMIN_USERNAME = "admin"`, `ADMIN_PASSWORD = "admin123"` (seed). La suite actual usa `34Maf15si` por BD de desarrollo persistente (`instance/app.db`), no por el seed — al migrar a `:memory:` hay que unificar.

**Cleanup uploads** (de `test_functional.py` líneas 23-28):

```23:28:test_functional.py
    avatars_dir = 'static/uploads/avatars'
    if os.path.exists(avatars_dir):
        for f in os.listdir(avatars_dir):
            if f != '.gitkeep':
                os.remove(os.path.join(avatars_dir, f))
```

Exponer como fixture `autouse` o helper `_clean_test_uploads()` llamado al inicio/fin de módulo integration.

**init_db** (solo referencia — no duplicar en conftest):

```9:18:models/__init__.py
def init_db(app: Flask) -> SQLAlchemy:
    """Inicializar base de datos."""
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Importar modelos (registro en metadata SQLAlchemy)
    from . import post  # pyright: ignore[reportUnusedImport]
    from . import user  # pyright: ignore[reportUnusedImport]
    
    return db
```

`create_app` ya llama `init_db(app)`; conftest no debe re-inicializar SQLAlchemy salvo tests que necesiten `db.session` directo (entonces usar `app.app_context()` como `create_admin.py`).

---

### `tests/integration/test_functional.py` (test, request-response + file-I/O)

**Analog:** `test_functional.py` (archivo completo, 142 líneas)

**Estructura secuencial / sesión** (líneas 16-19, 30-32):

```16:19:test_functional.py
def check(label, condition, detail=''):
    icon = '✅' if condition else '❌'
    print(f"{icon} {label:<45} {detail}")
    results.append(condition)
```

```30:32:test_functional.py
    r = c.post('/auth/login', data={'username':'admin','password':'34Maf15si'})
    check("Login admin → 302", r.status_code == 302, str(r.status_code))
```

**Migración pytest:** reemplazar `check(label, cond, detail)` por `assert cond, f"{label}: {detail}"` o parametrizar rutas públicas. Mantener **login sin `follow_redirects`** en el primer POST para que la cookie de sesión se establezca (comentario línea 30).

**GET loop público** (líneas 36-38):

```36:38:test_functional.py
    for path in ['/blog', '/health', '/metrics', '/info', '/api/status', '/api/posts']:
        r = c.get(path)
        check(f"GET {path}", r.status_code == 200, str(r.status_code))
```

Candidato a `@pytest.mark.parametrize("path", [...])`.

**JSON health** (líneas 40-46):

```40:46:test_functional.py
    r = c.get('/health')
    health = json.loads(r.data)
    check(
        "GET /health incluye email.configured",
        'email' in health and 'configured' in health['email'],
        str(health.get('email', {})),
    )
```

**POST multipart / Pillow** (líneas 82-88, 94-103):

```82:88:test_functional.py
    img = Image.new('RGB', (200, 150), color=(102, 126, 234))
    buf = io.BytesIO()
    img.save(buf, 'JPEG')
    buf.seek(0)
    r = c.post('/admin/upload-image',
               data={'image': (buf, 'sample.jpg')},
               content_type='multipart/form-data')
```

**Verificación en disco** (líneas 106-113):

```106:113:test_functional.py
    avatars = [f for f in os.listdir('static/uploads/avatars') if f != '.gitkeep']
    check("Avatar guardado en disco", len(avatars) > 0, avatars[0] if avatars else 'NINGUNO')
    ...
    check("DELETE avatar (vuelve a inicial)", len(avatars_after) == 0,
          'OK' if not avatars_after else f"Quedan: {avatars_after}")
```

**Errores HTTP** (líneas 122-126):

```122:126:test_functional.py
    r = c.get('/ruta-inexistente')
    check("GET /ruta-inexistente → 404", r.status_code == 404, str(r.status_code))
    r = c.get('/api/posts/slug-no-existe')
    check("GET /api/posts/slug-no-existe → 404", r.status_code == 404, str(r.status_code))
```

**Logout y protección** (líneas 128-134):

```128:134:test_functional.py
    r = c.get('/auth/logout', follow_redirects=True)
    check("GET /auth/logout", r.status_code == 200, str(r.status_code))
    r = c.get('/admin/')
    check("GET /admin/ post-logout → 302", r.status_code == 302, str(r.status_code))
```

**Exit / resumen** (líneas 136-141) — pytest gestiona exit code; no hace falta `sys.exit` ni lista global `results`.

**Scope de fixture recomendado:** la suite original es **una sesión de cliente con estado** (login → CRUD → logout). Opciones alineadas con el analog:
- **module-scoped** `client` + un test module que ejecuta en orden; o
- **class-scoped** con `TestFunctionalBattery`; o
- dividir en tests independientes con fixture `logged_in_client` que hace POST login (patrón más pytest-idiomático, más trabajo en fase 4).

---

### `requirements.txt` (config)

**Analog:** `requirements.txt`

**Patrón de secciones comentadas** (líneas 1-34):

```1:7:requirements.txt
# Core Flask
Flask>=2.3.3
Flask-WTF>=1.3.0
email-validator>=2.0.0
Werkzeug>=2.3.7
gunicorn==21.2.0
```

Añadir bloque `# Testing` al final con `pytest>=8.0` (versión a fijar en plan) y opcionalmente `pytest-cov`.

---

## Shared Patterns

### Application factory + DB en tests

**Source:** `app.py` + `config/config.py`  
**Apply to:** `conftest.py`, todos los tests integration

```python
# Patrón objetivo (composición, no existe aún en repo)
from app import create_app

@pytest.fixture
def app():
    application = create_app("testing")
    with application.app_context():
        yield application

@pytest.fixture
def client(app):
    return app.test_client()
```

### HTTP client / Flask-Login sesión

**Source:** `test_functional.py`  
**Apply to:** `tests/integration/*`

- Login: `POST /auth/login` con `data=dict`, **sin** `follow_redirects` en el primer login.
- Rutas autenticadas: reutilizar mismo `client`.
- Logout al final de la batería para asserts 302.

### Generación de imágenes de prueba

**Source:** `test_functional.py` (Pillow + BytesIO)  
**Apply to:** tests de upload

### Configuración segura para hooks git-secrets

**Source:** `config/config.py` (`TestingConfig.ADMIN_EMAIL`)  
**Apply to:** conftest y cualquier email hardcodeado en tests

```71:71:config/config.py
    ADMIN_EMAIL = 'contact-admin@localhost'
```

No usar emails reales ni contraseñas tipo app-password en fixtures (hook `.git/hooks/pre-commit` → `git secrets --pre_commit_hook`).

### Ignorar artefactos pytest

**Source:** `.gitignore` líneas 61-67

```61:67:.gitignore
# Pytest y cobertura
.pytest_cache/
.coverage
.coverage.*
coverage.xml
htmlcov/
```

Ya preparado; no requiere cambio para infra fase 4.

### CI (referencia, fase 6)

**Source:** `.github/workflows/type-check.yml`  
**Apply to:** futuro workflow pytest (no analog de pytest en repo)

Solo Pyright hoy: checkout → setup-python 3.11 → `pip install -r requirements.txt` → pyright. El workflow pytest de fase 6 puede copiar la estructura de steps de instalación.

---

## Hooks y puntos de extensión existentes

| Hook / extensión | Ubicación | Uso en fase 4 |
|------------------|-----------|---------------|
| `_seed_admin()` | `app.py:203-214` | Se ejecuta en cada `create_app()`; conftest debe compensar `is_approved` o fijar password conocido |
| `TestingConfig` | `config/config.py:65-71` | Config canónica para fixtures (`testing`) |
| `init_db()` | `models/__init__.py:9-18` | Invocado desde `create_app`; no tocar en tests salvo necesidad de `db.session` |
| `git-secrets` pre-commit | `.git/hooks/pre-commit` | Evitar secretos en `conftest` y tests |
| `.pytest_cache/` gitignore | `.gitignore:62` | Ya listo |
| GSD hooks | `.planning/config.json` `workflow.pattern_mapper` | Metadatos de workflow, no runtime tests |

**No existe:** `pytest.ini`, `conftest.py`, plugins Flask en `requirements.txt`, job CI de tests.

---

## No Analog Found

| File | Role | Data Flow | Reason |
|------|------|-----------|--------|
| `pytest.ini` | config | — | Ningún archivo ini/toml de pytest en el repo |
| `tests/conftest.py` (fixtures pytest) | hook | request-response | No hay otro `conftest` ni uso de `@pytest.fixture` en el codebase |
| Tests unitarios en `tests/unit/` | test | CRUD | Directorio `tests/` vacío; fase 5 |

Para fixtures pytest-Flask, el planner puede usar CONTEXT fase 4 + documentación externa; el analog operativo más cercano sigue siendo el script `test_functional.py`.

---

## Riesgos al migrar (del analog actual)

1. **Contraseña admin:** `test_functional.py` usa `34Maf15si`; `_seed_admin` crea `admin123`. Con `testing` + memoria, usar credenciales del seed o fixture que actualice password.
2. **`is_approved`:** seed por defecto deja admin no aprobado; copiar flags de `create_admin.py`.
3. **Orden y estado:** tests no son independientes en el analog; dividirlos exige re-login por test o client scoped.
4. **`os.chdir` absoluto:** rompe CI/otras máquinas; eliminar en migración.
5. **Conteo de checks:** ~29 aserciones vía `check()` (incluye loops); validar paridad tras migración con `pytest -v`.

---

## Metadata

**Analog search scope:** raíz del repo (`test_functional.py`, `app.py`, `config/`, `models/`, `create_admin.py`, `requirements.txt`, `.gitignore`, `.github/workflows/`, `tests/`, `.git/hooks/`)  
**Files scanned:** 12  
**Pattern extraction date:** 2026-05-20  
**RESEARCH.md fase 4:** no presente — patrones derivados del código y `04-CONTEXT.md`
