# Phase 5: Cobertura unitaria — Pattern Map

**Mapped:** 2026-05-20  
**Files analyzed:** 9 (nuevos/modificados en alcance de fase)  
**Analogs found:** 6 / 9

## Resumen ejecutivo

La fase 5 añade tests unitarios aislados sobre `models/` y utils críticos (`markdown_helpers`, `image_helpers`, `rate_limit`), con gate de cobertura ≥70% en esas carpetas. La infraestructura pytest ya existe (fase 4): `tests/conftest.py` con fixtures **module-scoped** para integración HTTP, `pytest.ini` mínimo y `pytest-cov` en `requirements.txt`. Los unitarios deben usar **app function-scoped** + BD `:memory:` fresca por test — patrón deliberadamente distinto al de integración.

**Analog operativo más cercano para modelos:** manipulación directa de `User`/`db.session` en `create_admin.py` y fixtures `admin_user`/`db_session` de `tests/conftest.py`, pero con scope `function` y sin cliente HTTP. **Para imágenes:** generación Pillow+`BytesIO` de `tests/integration/test_functional.py`. **Para cobertura:** flags documentados en `04-02-PLAN.md`; no hay `.coveragerc` previo.

---

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `tests/unit/test_user.py` | test | CRUD | `tests/conftest.py` + `create_admin.py` | role-match |
| `tests/unit/test_post.py` | test | CRUD | `tests/conftest.py` + uso de `Post` en integración | role-match |
| `tests/unit/test_markdown_helpers.py` | test | transform | — (función pura) | none |
| `tests/unit/test_image_helpers.py` | test | file-I/O | `tests/integration/test_functional.py` (Pillow) | partial |
| `tests/unit/test_rate_limit.py` | test | event-driven | `tests/conftest.py` (`client`) + `utils/rate_limit.py` | partial |
| `tests/unit/conftest.py` (extensión function-scoped) | hook | request-response | `tests/conftest.py` | exact (variante scope) |
| `tests/unit/__init__.py` | package marker | — | `tests/integration/__init__.py` | exact |
| `pytest.ini` o `.coveragerc` | config | batch | `pytest.ini` + `04-02-PLAN.md` | partial |
| `tests/conftest.py` (constantes compartidas) | hook | — | `tests/conftest.py` (actual) | exact |

---

## Pattern Assignments

### `tests/unit/conftest.py` — fixtures function-scoped (hook, request-response)

**Analog:** `tests/conftest.py` (misma factory, distinto scope)

**Decisión de CONTEXT:** no reutilizar fixtures module-scoped de integración. Colocar fixtures unitarias en `tests/unit/conftest.py` para que pytest las aplique solo bajo `tests/unit/` sin romper la batería HTTP.

**Imports y constantes reutilizables** (de `tests/conftest.py` líneas 1-16):

```1:16:tests/conftest.py
"""Fixtures pytest compartidas — create_app('testing'), admin seed, cleanup uploads."""

from __future__ import annotations

import os
from collections.abc import Generator

import pytest

from app import create_app
from models import db
from models.user import User

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'  # _seed_admin() en app.py
AVATARS_DIR = 'static/uploads/avatars'
```

**Patrón module-scoped existente (NO copiar scope):**

```28:56:tests/conftest.py
@pytest.fixture(scope='module')
def app():
    """App Flask con TestingConfig (SQLite en memoria, CSRF desactivado)."""
    application = create_app('testing')
    yield application


@pytest.fixture(scope='module')
def client(app):
    """Cliente de pruebas Werkzeug."""
    return app.test_client()


@pytest.fixture(scope='module')
def db_session(app) -> Generator:
    """Sesión SQLAlchemy dentro del contexto de la app."""
    with app.app_context():
        yield db
```

**Patrón objetivo function-scoped** (composición sobre analog; alineado con `TestingConfig` y RESEARCH fase 4):

```python
# tests/unit/conftest.py — patrón a implementar
from __future__ import annotations

from collections.abc import Generator

import pytest

from tests.conftest import ADMIN_PASSWORD, ADMIN_USERNAME  # reutilizar constantes
from app import create_app
from models import db
from models.user import User


@pytest.fixture(scope='function')
def app() -> Generator:
    """App fresca por test — SQLite :memory:, seed admin, teardown completo."""
    application = create_app('testing')
    with application.app_context():
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope='function')
def db_session(app) -> Generator:
    """Sesión SQLAlchemy aislada por test."""
    with app.app_context():
        yield db


@pytest.fixture(scope='function')
def admin_user(app, db_session) -> User:
    """Admin del seed aprobado — mismo compensado que integración."""
    with app.app_context():
        user = User.query.filter_by(username=ADMIN_USERNAME).first()
        assert user is not None, 'Seed admin no encontrado — revisar _seed_admin()'
        user.is_approved = True
        user.is_active = True
        db.session.commit()
        return user
```

**Notas del analog:**
- `create_app('testing')` ya ejecuta `db.create_all()` y `_seed_admin()` (`app.py`).
- Cada test de modelo obtiene BD vacía + seed; `Post.create_slug()` puede consultar slugs sin contaminación cruzada.
- Importar constantes desde `tests/conftest` evita duplicar credenciales documentadas.

---

### `tests/unit/test_user.py` (test, CRUD)

**Analog primario:** `create_admin.py` (CRUD directo en app context)  
**Analog secundario:** fixture `admin_user` en `tests/conftest.py`

**Imports pattern** (de `create_admin.py` + convención fase 4):

```python
from __future__ import annotations

import pytest

from models import db
from models.user import User
```

**Creación y persistencia de usuario** (de `create_admin.py` líneas 101-112):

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

**Tests de contraseña** — invocar métodos del modelo directamente (sin HTTP):

```55:59:models/user.py
    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password).decode('utf-8')

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)
```

**Patrón de test recomendado:**

```python
def test_check_password_after_set_password(app, db_session):
    with app.app_context():
        user = User.create_user('alice', 'alice@example.com', 'secret123')
        db.session.add(user)
        db.session.commit()
        assert user.check_password('secret123')
        assert not user.check_password('wrong')
```

**Reset token con tiempo** (CONTEXT: `freezegun` vs `unittest.mock` a discreción del plan):

```83:100:models/user.py
    def generate_reset_token(self) -> str:
        """Genera un token seguro de recuperación válido 1 hora."""
        token = secrets.token_urlsafe(32)
        self.reset_token = token
        self.reset_token_expires = datetime.now(timezone.utc) + timedelta(hours=1)
        return token

    def verify_reset_token(self, token: str) -> bool:
        """Devuelve True si el token es válido y no ha expirado."""
        if not self.reset_token or self.reset_token != token:
            return False
        if not self.reset_token_expires or datetime.now(timezone.utc) > self.reset_token_expires:
            return False
        return True
```

**Sin analog de mock temporal en repo** — usar `unittest.mock.patch('models.user.datetime')` o `freezegun` (no está en `requirements.txt`; preferir stdlib si basta).

**Propiedad `can_login` y `to_dict`:**

```76:79:models/user.py
    @property
    def can_login(self) -> bool:
        """El usuario puede iniciar sesión solo si está aprobado y activo."""
        return self.is_active and self.is_approved
```

```104:117:models/user.py
    def to_dict(self, include_email: bool = False) -> dict[str, Any]:
        data = {
            'id': self.id,
            'username': self.username,
            ...
        }
        if include_email:
            data['email'] = self.email
        return data
```

**Estructura de clase:** seguir `TestFunctionalBattery` solo si agrupa lógicamente; para unitarios, funciones `test_*` sueltas o clases `TestUserPassword`, `TestUserResetToken` (convención `Test*` ya en `pytest.ini`).

---

### `tests/unit/test_post.py` (test, CRUD)

**Analog:** `tests/conftest.py` (`admin_user` como autor) + campos usados en integración

**Post de prueba vía integración** (referencia de datos realistas):

```53:68:tests/integration/test_functional.py
    def test_06_create_and_publish_post(self, logged_in_client):
        r = logged_in_client.post(
            '/admin/post/new',
            data={
                'title': 'Post de verificación funcional',
                'content': (
                    '## Hola\n\nEste es un **post de prueba** con `código`.\n\n'
                    '![img](sample.jpg){.center}'
                ),
                'summary': 'Resumen demo',
                'tags': 'demo, funcional',
                'action': 'publish',
            },
            follow_redirects=True,
        )
```

**Patrón unitario directo** (sin HTTP):

```python
def test_publish_sets_published_at(app, db_session, admin_user):
    from models.post import Post

    with app.app_context():
        post = Post(
            title='Título',
            content='Cuerpo',
            slug='titulo',
            user_id=admin_user.id,
            tags='a, b , c',
        )
        db.session.add(post)
        db.session.commit()
        post.publish()
        assert post.is_published
        assert post.published_at is not None
```

**Métodos bajo TEST-04:**

```66:81:models/post.py
    def publish(self) -> None:
        self.is_published = True
        self.published_at = datetime.now(timezone.utc)

    def unpublish(self) -> None:
        self.is_published = False
        self.published_at = None

    @property
    def tag_list(self) -> list[str]:
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
        return []
```

```84:93:models/post.py
    @property
    def featured_image_url(self) -> str | None:
        if self._manual_featured_image_url:
            return self._manual_featured_image_url
        return extract_first_markdown_image_url(self.content)

    @featured_image_url.setter
    def featured_image_url(self, value: str | None) -> None:
        self._manual_featured_image_url = value
```

**`create_slug` con unicidad** — requiere BD y consulta:

```121:137:models/post.py
    @classmethod
    def create_slug(cls, title: str) -> str:
        import re
        slug = re.sub(r'[^\w\s-]', '', title.lower())
        slug = re.sub(r'[\s_-]+', '-', slug)
        slug = slug.strip('-')
        original_slug = slug
        counter = 1
        while cls.query.filter_by(slug=slug).first():
            slug = f"{original_slug}-{counter}"
            counter += 1
        return slug
```

**Test de colisión:** crear dos posts con mismo título base en un test; segundo slug debe ser `titulo-1`.

**Cuidado:** `increment_views()` hace `db.session.commit()` interno — fuera de alcance TEST-04; no testear salvo que se necesite cobertura incidental.

---

### `tests/unit/test_markdown_helpers.py` (test, transform)

**Analog:** ninguno en repo (función pura, sin tests previos)

**Código bajo prueba:**

```8:18:utils/markdown_helpers.py
def extract_first_markdown_image_url(markdown_content: str | None) -> str | None:
    """Extrae la URL de la primera imagen Markdown para IMG-01 (imagen destacada)."""
    if not markdown_content or not markdown_content.strip():
        return None

    match = re.search(r'!\[.*?\]\((.*?)\)', markdown_content)
    if not match:
        return None

    url = match.group(1).strip()
    return url or None
```

**Patrón de test (sin fixture `app`):**

```python
from __future__ import annotations

import pytest

from utils.markdown_helpers import extract_first_markdown_image_url


@pytest.mark.parametrize(
    'content,expected',
    [
        (None, None),
        ('', None),
        ('   ', None),
        ('Texto sin imagen', None),
        ('![alt](https://cdn.example/img.jpg)', 'https://cdn.example/img.jpg'),
        ('## T\n\n![x](sample.jpg){.center}', 'sample.jpg'),
    ],
)
def test_extract_first_markdown_image_url(content, expected):
    assert extract_first_markdown_image_url(content) == expected
```

**Convención pytest del proyecto** (`pytest.ini`):

```1:6:pytest.ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -ra
```

Usar `@pytest.mark.parametrize` para casos borde — recomendado en `.planning/codebase/TESTING.md` pero aún no aplicado en repo.

---

### `tests/unit/test_image_helpers.py` (test, file-I/O)

**Analog:** `tests/integration/test_functional.py` (generación de bytes JPEG con Pillow)

**Generación de imagen en memoria** (líneas 79-83):

```79:83:tests/integration/test_functional.py
        img = Image.new('RGB', (200, 150), color=(102, 126, 234))
        buf = io.BytesIO()
        img.save(buf, 'JPEG')
        buf.seek(0)
```

**Patrón unitario** — llamar util directamente, no endpoint HTTP:

```python
import io

from PIL import Image

from utils.image_helpers import optimize_image_bytes_for_upload


def _jpeg_bytes(width: int, height: int) -> bytes:
    img = Image.new('RGB', (width, height), color=(102, 126, 234))
    buf = io.BytesIO()
    img.save(buf, 'JPEG')
    return buf.getvalue()


def test_optimize_image_bytes_respects_max_bytes():
    raw = _jpeg_bytes(3000, 2000)
    result = optimize_image_bytes_for_upload(raw, max_bytes=200_000)
    assert result.startswith(b'\xff\xd8')  # magic JPEG
    assert len(result) <= 200_000
```

**Función bajo prueba:**

```28:43:utils/image_helpers.py
def optimize_image_bytes_for_upload(raw: bytes, max_bytes: int = 200_000) -> bytes:
    img = Image.open(io.BytesIO(raw))
    img = _to_rgb(img)
    resample = Image.Resampling.LANCZOS
    img.thumbnail((_MAX_DIMENSION, _MAX_DIMENSION), resample)
    ...
    return best
```

**Casos sugeridos:** RGBA→RGB (fondo blanco), imagen ya pequeña, `max_bytes` muy bajo (devuelve mejor esfuerzo aunque supere límite). **Sin analog** para assert de formato — derivar de RESEARCH/CONTEXT fase 2 (IMG-04).

**No requiere** fixture `app` ni disco — solo bytes en memoria.

---

### `tests/unit/test_rate_limit.py` (test, event-driven)

**Analog parcial:** decorador en `utils/rate_limit.py`; contexto Flask vía `app.test_request_context()` (patrón Flask docs, no usado aún en repo)

**Código bajo prueba:**

```14:36:utils/rate_limit.py
def rate_limited(max_calls: int = 3, period: int = 3600) -> Callable[[F], F]:
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            if request.method != 'POST':
                return func(*args, **kwargs)

            client_ip = request.remote_addr or 'unknown'
            now = time.time()
            calls = _rate_limit_storage[client_ip]
            ...
            if len(calls) >= max_calls:
                abort(429)
            calls.append(now)
            return func(*args, **kwargs)
        return wrapper
    return decorator
```

**CONTEXT:** probar ventana y máximo **sin HTTP** — usar `app.test_request_context(method='POST', environ_base={'REMOTE_ADDR': '127.0.0.1'})` + mock de `time.time`.

**Fixture de limpieza (sin analog):**

```python
import pytest

from utils import rate_limit as rl


@pytest.fixture(autouse=True)
def _clear_rate_limit_storage():
    rl._rate_limit_storage.clear()
    yield
    rl._rate_limit_storage.clear()
```

**Patrón de test con mock temporal:**

```python
from unittest.mock import patch

from flask import abort


def test_rate_limited_blocks_after_max_calls(app):
    calls = []

    @rl.rate_limited(max_calls=2, period=60)
    def dummy():
        calls.append(1)
        return 'ok'

    with app.test_request_context(method='POST', environ_base={'REMOTE_ADDR': '10.0.0.1'}):
        with patch('utils.rate_limit.time.time', side_effect=[100.0, 100.0, 100.0]):
            assert dummy() == 'ok'
            assert dummy() == 'ok'
            with pytest.raises(Exception):  # werkzeug.exceptions.TooManyRequests
                dummy()
```

**Nota:** GET debe bypass — `request.method != 'POST'` → no cuenta. **Sin analog** de `freezegun`; stdlib `unittest.mock.patch` es suficiente y evita nueva dependencia.

---

### `pytest.ini` o `.coveragerc` (config, batch)

**Analog primario:** `pytest.ini` existente  
**Analog secundario:** flags en `04-02-PLAN.md` y `.gitignore` para artefactos

**Estado actual:**

```1:8:pytest.ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -ra
filterwarnings =
    ignore::DeprecationWarning
```

**Comando documentado en fase 4** (`04-02-PLAN.md`):

```bash
pytest --cov=models --cov=utils --cov-report=term-missing
```

**Requisitos TEST-06 (CONTEXT):**
- Medir solo `models/` y `utils/`
- Umbral ≥70%
- Excluir: `utils/mail.py`, `utils/wxr.py`, `utils/logging_config.py`

**Opción A — `.coveragerc` (recomendada si gate es persistente):**

```ini
[run]
source =
    models
    utils
omit =
    utils/mail.py
    utils/wxr.py
    utils/logging_config.py

[report]
fail_under = 70
show_missing = True
skip_covered = False
```

Uso: `pytest --cov --cov-report=term-missing` (pytest-cov lee `.coveragerc` automáticamente).

**Opción B — solo `pytest.ini`:**

```ini
addopts = -ra --cov=models --cov=utils --cov-report=term-missing --cov-fail-under=70
```

Requiere `--cov-config` o duplicar `omit` vía `--cov-config=.coveragerc` parcial. **Fase 4 evitó `--cov` en addopts** (`04-01-PLAN.md`); fase 5 puede añadirlo o documentar comando explícito para no ralentizar integración en cada `pytest -v`.

**Artefactos ya ignorados** (`.gitignore` líneas 61-66):

```61:66:.gitignore
# Pytest y cobertura
.pytest_cache/
.coverage
.coverage.*
coverage.xml
htmlcov/
```

---

### `tests/unit/__init__.py` (package marker)

**Analog:** `tests/integration/__init__.py`

```1:1:tests/integration/__init__.py
"""Tests de integración HTTP."""
```

Patrón: docstring de una línea en español; sin lógica.

---

## Shared Patterns

### Application factory + BD aislada (unit vs integration)

**Source:** `tests/conftest.py` (integración, module) + CONTEXT fase 5 (unit, function)  
**Apply to:** `tests/unit/test_user.py`, `tests/unit/test_post.py`

| Aspecto | Integración (`tests/conftest.py`) | Unitarios (`tests/unit/conftest.py`) |
|---------|-----------------------------------|--------------------------------------|
| Scope | `module` | `function` |
| BD | `:memory:` compartida en módulo | `:memory:` fresca por test |
| Teardown | No explícito | `db.session.remove()` + `db.drop_all()` |
| Cliente HTTP | `client`, `logged_in_client` | No usar — probar modelos/utils directamente |

### Config de tests

**Source:** `config/config.py` (`TestingConfig`)  
**Apply to:** todas las fixtures que llamen `create_app`

```65:71:config/config.py
class TestingConfig(Config):
    """Configuración para tests"""
    TESTING = True
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    ADMIN_EMAIL = 'contact-admin@localhost'
```

### Constantes y seed admin

**Source:** `tests/conftest.py` + `app.py` (`_seed_admin`)  
**Apply to:** tests de `Post` que necesiten `user_id`

Reutilizar `ADMIN_USERNAME`, `ADMIN_PASSWORD`; fixture `admin_user` compensa `is_approved=False` del seed.

### Generación de imágenes Pillow

**Source:** `tests/integration/test_functional.py`  
**Apply to:** `tests/unit/test_image_helpers.py`

`Image.new` → `BytesIO` → `save('JPEG')` → bytes o `seek(0)` según API bajo prueba.

### Docstrings y estilo de módulo test

**Source:** `tests/integration/test_functional.py`

```1:15:tests/integration/test_functional.py
"""Batería funcional E2E — paridad con test_functional.py (31 checks)."""

from __future__ import annotations
...
class TestFunctionalBattery:
    """Orden de métodos = orden de ejecución (sesión compartida vía logged_in_client)."""
```

Unitarios: docstring de módulo en español; asserts con mensaje opcional `f'...'` como en integración.

### Parametrize para utils puros

**Source:** convención pytest (`pytest.ini`) + gap documentado en `TESTING.md`  
**Apply to:** `test_markdown_helpers.py`, casos borde de `tag_list`, `can_login`

### Cobertura pytest-cov

**Source:** `requirements.txt` + ROADMAP TEST-06  
**Apply to:** gate de fase 5

```36:39:requirements.txt
# Testing
pytest>=8.0
pytest-flask>=1.3.0
pytest-cov>=6.0
```

Comando de verificación:

```bash
pytest tests/unit/ --cov=models --cov=utils --cov-report=term-missing --cov-fail-under=70
```

(Ajustar si `.coveragerc` centraliza `source` y `omit`.)

---

## No Analog Found

| File | Role | Data Flow | Reason |
|------|------|-----------|--------|
| `tests/unit/test_markdown_helpers.py` | test | transform | No hay tests de funciones puras en el repo; solo referencia el uso en `Post.featured_image_url` |
| `tests/unit/test_rate_limit.py` | test | event-driven | No hay tests con `unittest.mock`, `freezegun` ni `test_request_context` en el codebase |
| `.coveragerc` | config | batch | No existe; solo `pytest.ini` mínimo y mención en planes fase 4 |

Para estos archivos, el planner debe usar RESEARCH fase 4 (pytest-cov), CONTEXT fase 5 (exclusiones, umbral 70%) y documentación pytest-cov/coverage.py.

---

## Riesgos y diferencias respecto a analogs

1. **Scope de fixtures:** redefinir `app` en `tests/unit/conftest.py` no afecta integración; no cambiar scope en `tests/conftest.py` raíz.
2. **`Post.create_slug`:** depende de `cls.query` — siempre dentro de `app.app_context()` con BD function-scoped.
3. **`rate_limit` storage global:** `_rate_limit_storage` es módulo-level; obligatorio `clear()` en fixture autouse para aislamiento.
4. **`increment_views`:** hace commit interno — evitar en tests unitarios de `Post` salvo test dedicado.
5. **Cobertura vs velocidad:** añadir `--cov` a `addopts` global ejecuta coverage también en integración; valorar comando/documentación separada.
6. **Tokens con tiempo:** preferir `unittest.mock.patch` sobre nueva dep `freezegun` (discreción CONTEXT).

---

## Metadata

**Analog search scope:** `tests/`, `test_functional.py`, `models/`, `utils/`, `create_admin.py`, `config/config.py`, `pytest.ini`, `requirements.txt`, `.gitignore`, `.planning/phases/04-infraestructura-pytest/`  
**Files scanned:** 18  
**Pattern extraction date:** 2026-05-20  
**RESEARCH.md fase 5:** no presente — patrones derivados de `05-CONTEXT.md`, fase 4 y código actual
