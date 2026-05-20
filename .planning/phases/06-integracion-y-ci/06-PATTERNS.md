# Phase 6: Integración y CI — Pattern Map

**Mapped:** 2026-05-20  
**Files analyzed:** 5 (nuevos en alcance de fase)  
**Analogs found:** 5 / 5

## Resumen ejecutivo

La infraestructura pytest de fases 4–5 ya define `tests/conftest.py` (module-scoped, `create_app('testing')`, CSRF **off**) y `tests/integration/test_functional.py` (HTTP + `json.loads`, sesión vía `logged_in_client`). La fase 6 añade módulos de integración **focalizados** y un workflow CI paralelo a `type-check.yml`. Los nuevos tests deben **reutilizar** fixtures raíz para el camino feliz (contacto, health con config por defecto) y declarar fixtures locales en `tests/integration/conftest.py` solo para overrides (CSRF on, mock de mail, config sin `ADMIN_EMAIL`). El mock de correo sigue el estilo de `tests/unit/utils/test_rate_limit.py` (`unittest.mock.patch`). No existe workflow de pytest en el repo; `type-check.yml` es el único analog de GitHub Actions.

---

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `tests/integration/conftest.py` | hook/fixture provider | request-response | `tests/conftest.py` | exact |
| `tests/integration/test_auth_csrf.py` | test (integration) | request-response | `tests/integration/test_functional.py` + `tests/conftest.py` (`logged_in_client`) | exact |
| `tests/integration/test_contact.py` | test (integration) | request-response | `tests/integration/test_functional.py` (`test_03`, POST patterns) | exact |
| `tests/integration/test_health.py` | test (integration) | request-response | `tests/integration/test_functional.py` (`test_03_health_email_block`) | exact |
| `.github/workflows/tests.yml` | config (CI) | batch | `.github/workflows/type-check.yml` | exact |

---

## Pattern Assignments

### `tests/integration/conftest.py` (hook, request-response)

**Analog:** `tests/conftest.py` (fixtures compartidas)  
**Analog secundario:** `tests/unit/conftest.py` (contraste de scope: function vs module)

**Imports pattern** (líneas 3-12 de `tests/conftest.py`):

```3:12:tests/conftest.py
from __future__ import annotations

import os
from collections.abc import Generator

import pytest

from app import create_app
from models import db
from models.user import User
```

**Fixture app module-scoped** (líneas 28-32):

```28:32:tests/conftest.py
@pytest.fixture(scope='module')
def app():
    """App Flask con TestingConfig (SQLite en memoria, CSRF desactivado)."""
    application = create_app('testing')
    yield application
```

**Override CSRF para tests dedicados** (CONTEXT TEST-07 — no copiar `TestingConfig` tal cual):

```65:71:config/config.py
class TestingConfig(Config):
    """Configuración para tests"""
    TESTING = True
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    ADMIN_EMAIL = 'contact-admin@localhost'
```

Patrón recomendado en `tests/integration/conftest.py`:

```python
@pytest.fixture(scope='module')
def csrf_app() -> Generator:
    application = create_app('testing')
    application.config['WTF_CSRF_ENABLED'] = True
    yield application

@pytest.fixture(scope='module')
def csrf_client(csrf_app):
    return csrf_app.test_client()
```

**Helper token CSRF** (sin analog en repo; alineado con `templates/auth/login.html` línea 13 y Flask-WTF):

- GET `/auth/login` → extraer `csrf_token` del HTML (`re.search(r'name="csrf_token" value="([^"]+)"', ...)`) **o**
- Dentro de `csrf_app.app_context()`: `from flask_wtf.csrf import generate_csrf; token = generate_csrf()`

**Mock de mail** (CONTEXT TEST-08; analog de mock en unit tests):

```5:7:tests/unit/utils/test_rate_limit.py
from unittest.mock import MagicMock, patch

import pytest
```

Fixture o context manager sugerido:

```python
@pytest.fixture
def mock_enqueue_message():
    with patch('utils.mail.enqueue_message') as mock:
        yield mock
```

Alternativa aceptable (CONTEXT): `patch('utils.mail.threading.Thread')` si se quiere evitar hilos en CI — preferir `enqueue_message` por assert directo de `context='contact_form'`.

**Reutilizar constantes** del conftest raíz (no duplicar credenciales):

```14:16:tests/conftest.py
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'  # _seed_admin() en app.py
AVATARS_DIR = 'static/uploads/avatars'
```

Import: `from tests.conftest import ADMIN_PASSWORD, ADMIN_USERNAME`

**Evitar:** function-scoped `app` como en `tests/unit/conftest.py` salvo tests que muten config de forma incompatible en el mismo módulo.

---

### `tests/integration/test_auth_csrf.py` (test, request-response)

**Analog:** `tests/conftest.py` (login POST) + `tests/integration/test_functional.py` (asserts HTTP)

**Login exitoso con CSRF** (patrón de `logged_in_client`, líneas 60-68):

```60:68:tests/conftest.py
@pytest.fixture(scope='module')
def logged_in_client(client, admin_user):
    """Cliente con sesión admin (POST login → 302, cookie establecida)."""
    response = client.post(
        '/auth/login',
        data={'username': ADMIN_USERNAME, 'password': ADMIN_PASSWORD},
    )
    assert response.status_code == 302, f'Login falló: {response.status_code}'
    return client
```

Con `csrf_client`, el POST debe incluir `csrf_token` válido; sin token → **400** (Flask-WTF `CSRFError`).

**Ruta bajo prueba** (`views/auth.py` líneas 18-23):

```18:23:views/auth.py
@auth_bp.route('/login', methods=['GET', 'POST'])
def login() -> ResponseReturnValue:
    if current_user.is_authenticated:
        return redirect(url_for('main.blog'))

    if request.method == 'POST':
```

**API no debe romperse** (CONTEXT — exempt en factory):

```80:81:app.py
    # API JSON/CORS: endpoints programáticos sin formularios HTML del CMS
    csrf.exempt(api_bp)
```

Test de regresión sugerido con `csrf_client`:

```python
r = csrf_client.get('/api/status')  # o /api/posts
assert r.status_code == 200
```

**Estructura de test** (de `test_functional.py`):

```14:20:tests/integration/test_functional.py
class TestFunctionalBattery:
    """Orden de métodos = orden de ejecución (sesión compartida vía logged_in_client)."""

    def test_01_session_after_login(self, logged_in_client):
        """Login vía fixture logged_in_client (POST → 302); sesión activa en admin."""
        r = logged_in_client.get('/admin/')
        assert r.status_code == 200, f'Login admin → sesión: {r.status_code}'
```

Para CSRF: clase `TestAuthCsrf` o funciones sueltas; **no** depender de `logged_in_client` del conftest raíz (CSRF off). Usar `csrf_client` + helper de token.

**Casos mínimos (CONTEXT TEST-07):**

| Caso | Esperado |
|------|----------|
| POST `/auth/login` sin `csrf_token` | 400 |
| POST `/auth/login` con token válido + credenciales seed | 302 |
| GET `/api/status` con app CSRF on | 200 (exempt) |

---

### `tests/integration/test_contact.py` (test, request-response)

**Analog:** `tests/integration/test_functional.py` (POST + redirects) + `views/main.py` + `utils/mail.py`

**Cliente:** fixture `client` de `tests/conftest.py` (CSRF off — `ContactForm` con `hidden_tag()` sigue funcionando en testing).

**Endpoint y campos** (`views/main.py` + `forms/contact.py`):

```31:54:views/main.py
@main_bp.route('/contacto', methods=['GET', 'POST'])
@rate_limited(max_calls=3, period=3600)
def contact() -> ResponseReturnValue:
    """Formulario público de contacto con honeypot y rate limit."""
    form = ContactForm()
    ...
        enqueue_contact_email_to_admin(
            name=(form.name.data or '').strip(),
            ...
        )
        flash(success_msg, 'success')
        return redirect(url_for('main.contact'))
```

```10:38:forms/contact.py
    name = StringField(
        'Nombre',
        validators=[
            DataRequired(message='El nombre es obligatorio'),
            ...
    )
    ...
    website = StringField('Website')
```

**POST de prueba** (mismo estilo que `test_06_create_and_publish_post`):

```54:67:tests/integration/test_functional.py
        r = logged_in_client.post(
            '/admin/post/new',
            data={
                'title': 'Post de verificación funcional',
                ...
            },
            follow_redirects=True,
        )
        assert r.status_code == 200, f'POST /admin/post/new (publicar): {r.status_code}'
```

Adaptar a `/contacto`:

```python
data = {
    'name': 'Test User',
    'email': 'test@example.com',
    'subject': 'Asunto de prueba',
    'message': 'Mensaje de prueba con más de diez caracteres.',
    'website': '',  # honeypot vacío
}
r = client.post('/contacto', data=data, follow_redirects=True)
assert r.status_code == 200
```

**Mock y assert** (TARGET `enqueue_message`, líneas 29-47 de `utils/mail.py`):

```29:47:utils/mail.py
def enqueue_message(msg: Message, *, context: str = 'email') -> None:
    ...
    threading.Thread(target=_worker, daemon=True).start()
```

```247:247:utils/mail.py
    enqueue_message(msg, context='contact_form')
```

Patrón de test:

```python
with patch('utils.mail.enqueue_message') as mock_enqueue:
    r = client.post('/contacto', data={...}, follow_redirects=True)
    assert r.status_code == 200
    mock_enqueue.assert_called_once()
    assert mock_enqueue.call_args.kwargs['context'] == 'contact_form'
    recipients = mock_enqueue.call_args.args[0].recipients
    assert app.config['ADMIN_EMAIL'] in recipients
```

**Rate limit:** limpiar storage como en unit tests si se ejecutan varios POST en el mismo módulo:

```13:17:tests/unit/utils/test_rate_limit.py
@pytest.fixture(autouse=True)
def _clear_rate_limit_storage():
    rl._rate_limit_storage.clear()
    yield
    rl._rate_limit_storage.clear()
```

Importar `utils.rate_limit as rl` y replicar fixture `autouse` en este módulo o en `tests/integration/conftest.py`.

**Sin ADMIN_EMAIL** (opcional): override `app.config['ADMIN_EMAIL'] = None` → flash error, **sin** llamada a `enqueue_message` (`views/main.py` líneas 43-45).

---

### `tests/integration/test_health.py` (test, request-response)

**Analog:** `tests/integration/test_functional.py` (`test_03_health_email_block`)

**Patrón JSON existente** (líneas 27-34):

```27:34:tests/integration/test_functional.py
    def test_03_health_email_block(self, logged_in_client):
        r = logged_in_client.get('/health')
        health = json.loads(r.data)
        assert 'email' in health and 'configured' in health['email'], (
            f'GET /health incluye email.configured: {health.get("email", {})}'
        )
        r = logged_in_client.get('/health/email')
        assert r.status_code in (200, 503), f'GET /health/email: {r.status_code}'
```

**Implementación de referencia** (`app.py`):

```129:147:app.py
    @app.route('/health')
    def health() -> ResponseReturnValue:
        ...
        email_status = mail_config_status(smtp_probe=False)
        overall = 'healthy' if email_status.get('configured') else 'degraded'
        return jsonify({
            'status': overall,
            'database': db_status,
            'email': email_status,
            ...
        }), 200
```

```149:162:app.py
    @app.route('/health/email')
    def health_email() -> ResponseReturnValue:
        ...
        if not email_status.get('configured'):
            return jsonify({
                'status': 'misconfigured',
                'email': email_status,
                ...
            }), 503
```

**Casos (CONTEXT TEST-09):**

| Test | Setup | Assert |
|------|-------|--------|
| `/health` OK | `client` + `TestingConfig` (`ADMIN_EMAIL` set, sin SMTP) | 200, `status` in (`healthy`, `degraded`), bloque `email` presente |
| `/health` degraded | fixture `app` con `ADMIN_EMAIL=None` o `mail_config_status` forzado | `status == 'degraded'` |
| `/health/email` misconfigured | `client` (sin `MAIL_USERNAME`/`MAIL_PASSWORD` en testing) | 503, `status == 'misconfigured'` |
| `?probe=1` | **No** en CI por defecto; opcional con `patch('utils.mail.smtplib')` | Solo si se documenta en PLAN |

**Fixture config override** (sin analog exacto; patrón de override post-factory):

```python
@pytest.fixture(scope='module')
def app_no_admin_email():
    application = create_app('testing')
    application.config['ADMIN_EMAIL'] = None
    yield application

@pytest.fixture(scope='module')
def client_no_admin(app_no_admin_email):
    return app_no_admin_email.test_client()
```

**Cliente anónimo:** usar `client` (no `logged_in_client`) — health es público.

---

### `.github/workflows/tests.yml` (config, batch)

**Analog:** `.github/workflows/type-check.yml` (estructura completa)

**Triggers y job** (líneas 1-11):

```1:11:.github/workflows/type-check.yml
name: Type Checking

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  type-check:
    runs-on: ubuntu-latest
```

**Checkout + Python 3.11 + cache pip** (líneas 14-20):

```14:20:.github/workflows/type-check.yml
    - uses: actions/checkout@v4

    - name: Set up Python 3.11
      uses: actions/setup-python@v5
      with:
        python-version: '3.11'
        cache: 'pip'
```

**Install dependencies** (líneas 22-24):

```22:24:.github/workflows/type-check.yml
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
```

**Paso de tests (CONTEXT TEST-03)** — sustituir bloque Pyright por:

```yaml
    - name: Run pytest with coverage gate
      run: |
        pytest tests/ --cov --cov-report=term-missing --cov-fail-under=70
```

**Convenciones del repo:**

- `pytest.ini`: `testpaths = tests` — no hace falta path explícito más allá de `tests/`
- `.coveragerc`: `fail_under = 70`, `omit` incluye `utils/mail.py` (mail no penaliza cobertura)
- `requirements.txt` ya declara `pytest`, `pytest-flask`, `pytest-cov` (líneas 37-39)
- **No** añadir `--cov` a `pytest.ini` `addopts` (anti-pattern fase 5)
- Workflow **paralelo** a type-check: mismo `on`, job id distinto (`pytest` / `tests`)

**Nombre sugerido:** `name: Tests` o `name: Pytest`

---

## Shared Patterns

### Fixtures raíz (integración HTTP)

**Source:** `tests/conftest.py`  
**Apply to:** `test_contact.py`, `test_health.py` (camino feliz); `test_functional.py` existente

```28:38:tests/conftest.py
@pytest.fixture(scope='module')
def app():
    """App Flask con TestingConfig (SQLite en memoria, CSRF desactivado)."""
    application = create_app('testing')
    yield application


@pytest.fixture(scope='module')
def client(app):
    """Cliente de pruebas Werkzeug."""
    return app.test_client()
```

### Asserts HTTP + JSON

**Source:** `tests/integration/test_functional.py`  
**Apply to:** `test_health.py`, partes de `test_auth_csrf.py`

```python
import json

r = client.get('/health')
assert r.status_code == 200
health = json.loads(r.data)
assert health['status'] in ('healthy', 'degraded')
```

### Mock de dependencias externas

**Source:** `tests/unit/utils/test_rate_limit.py`  
**Apply to:** `test_contact.py`, tests opcionales de `?probe=1` en health

```29:34:tests/unit/utils/test_rate_limit.py
    with patch.object(rl, 'time') as mock_time, patch.object(rl, 'request', mock_request):
        mock_time.time.side_effect = [1000.0, 1001.0, 1002.0]
        assert handler() == 'ok'
        assert handler() == 'ok'
        with pytest.raises(TooManyRequests):
            handler()
```

Para mail: `patch('utils.mail.enqueue_message')` en el namespace donde se invoca (`views/main.py` importa desde `utils.mail` → parchear `utils.mail.enqueue_message`).

### CSRFProtect + API exempt

**Source:** `app.py`  
**Apply to:** `test_auth_csrf.py`, validación de no regresión API

```52:52:app.py
    csrf = CSRFProtect(app)
```

```80:81:app.py
    csrf.exempt(api_bp)
```

### Documentación de comando CI

**Source:** `README.md` líneas 229-235  
**Apply to:** cuerpo del workflow y PLAN de fase 6

```bash
.venv/bin/pytest tests/ --cov --cov-report=term-missing --cov-fail-under=70
```

---

## No Analog Found

| File | Role | Data Flow | Reason |
|------|------|-----------|--------|
| — | — | — | Todos los archivos del alcance tienen analog en el repo |

**Notas para el planner (sin analog directo en código):**

| Necesidad | Guía |
|-----------|------|
| Extracción `csrf_token` en tests | Patrón Flask-WTF estándar; templates usan `csrf_token()` — ver `templates/auth/login.html:13` |
| Fixture `app` con config parcial | Override post-`create_app('testing')`; no hay precedente en repo pero alineado con CONTEXT |
| Workflow pytest en Actions | Primer workflow de tests; copiar estructura de `type-check.yml` al 100% salvo el paso final |

---

## Metadata

**Analog search scope:** `tests/`, `tests/integration/`, `tests/unit/`, `.github/workflows/`, `app.py`, `views/`, `utils/mail.py`, `config/config.py`, `forms/`, `pytest.ini`, `.coveragerc`, `requirements.txt`, `test_functional.py`  
**Files scanned:** ~25  
**Pattern extraction date:** 2026-05-20  
**Upstream:** `.planning/phases/06-integracion-y-ci/06-CONTEXT.md` (sin `06-RESEARCH.md`)
