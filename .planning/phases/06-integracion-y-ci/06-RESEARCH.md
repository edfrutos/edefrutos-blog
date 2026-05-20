# Phase 6: Integración y CI — Research

**Researched:** 2026-05-20  
**Domain:** Tests de integración HTTP (Flask test_client), CSRF Flask-WTF, mock de email, health checks, GitHub Actions pytest  
**Confidence:** HIGH

## Summary

La fase 6 cierra el milestone v1.1 de testing añadiendo tests de integración HTTP focalizados (login, CSRF, contacto con email mockeado, health con config válida/inválida) y un workflow GitHub Actions que ejecuta `pytest` en cada PR, en paralelo al workflow Pyright existente.

El proyecto ya dispone de infraestructura sólida: `pytest` + `pytest-flask` + `pytest-cov` en `requirements.txt`, `tests/conftest.py` con `create_app('testing')`, batería funcional de 12 tests en `tests/integration/test_functional.py`, y cobertura gate ≥70% verificada (96.9% en fase 5). Lo que falta es la capa de integración **con CSRF activo**, **asserts de enqueue de email**, **health con overrides explícitos de config** (evitando fugas de `.env` local), y el workflow CI.

Verificación local [VERIFIED: ejecución en repo, 2026-05-20]:
- Con `WTF_CSRF_ENABLED=True`: POST sin `csrf_token` → **400**; POST con token extraído del HTML → **302** (contacto/login).
- `/health` con SMTP simulado en config → `status: healthy`, bloque `email` presente.
- `/health` sin credenciales SMTP → `status: degraded`, HTTP 200.
- `/health/email` sin SMTP → `status: misconfigured`, HTTP **503**.
- 4º POST consecutivo a `/contacto` → **429** (rate limit activo — hay que resetear o mockear en tests).

**Primary recommendation:** Crear fixtures function-scoped en `tests/integration/conftest.py` (`csrf_client`, `health_app`, `mail_capture`); tests nuevos en `test_http_flows.py` y `test_health.py`; workflow `.github/workflows/tests.yml` espejo de `type-check.yml` con matrix Python 3.11 y `pytest tests/ --cov --cov-fail-under=70`. No se requieren secrets SMTP en CI si se mockea `enqueue_message`.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

#### CSRF en integración (TEST-07)
- Usar `create_app('testing')` pero **habilitar CSRF** en tests dedicados (`WTF_CSRF_ENABLED=True` vía fixture o sub-app config override)
- Verificar POST sin token → 400; POST con token válido → éxito
- API blueprint ya exempt (`csrf.exempt(api_bp)`) — no romper tests API existentes

#### Email mock (TEST-08)
- Mockear `utils.mail.enqueue_message` o `threading.Thread` para no enviar SMTP real
- Assert: llamada con `context='contact_form'` y recipients incluyen `ADMIN_EMAIL`
- No depender de credenciales SMTP en CI

#### Health (TEST-09)
- `/health` con config válida (TestingConfig + ADMIN_EMAIL) → 200, bloque `email`
- `/health` sin ADMIN_EMAIL (override config) → `degraded` o equivalente
- `/health/email` sin credenciales SMTP → 503 misconfigured
- Parámetro `probe` **no** en CI por defecto (evita red SMTP); prueba opcional con mock del cliente SMTP

#### CI GitHub Actions (TEST-03)
- Nuevo workflow `.github/workflows/tests.yml` (o `pytest.yml`) en push/PR a `main`
- Pasos: checkout, Python 3.11, pip install -r requirements.txt, `pytest tests/ --cov --cov-fail-under=70`
- Paralelo al workflow `type-check` existente

#### Fixtures
- Reutilizar `tests/conftest.py` para cliente; añadir fixtures en `tests/integration/conftest.py` si hace falta (csrf client, mail mock)

### Claude's Discretion
- 2–3 PLAN.md (integration tests / CI workflow)
- División contacto+csrf vs health+mail vs CI

### Deferred Ideas (OUT OF SCOPE)
- E2E Playwright (TEST-10)
- Cobertura views/
- Endurecimiento Pyright TYPE-06 (opcional si queda tiempo)
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| TEST-03 | CI ejecuta pytest en cada PR (GitHub Actions) | Workflow espejo de `type-check.yml`; matrix `python-version: ['3.11']`; sin secrets; comando gate ya validado en fase 5 |
| TEST-07 | Flujos HTTP con `app.test_client()`: login, CSRF en POST, contacto (mock mail) | Fixtures `csrf_client`; extracción token vía GET+regex o `generate_csrf()`; login 302/200; contacto 400/302 |
| TEST-08 | Email: mock SMTP — verificar enqueue sin envío real | `monkeypatch.setattr('utils.mail.enqueue_message', ...)`; assert `context='contact_form'`, `recipients=[ADMIN_EMAIL]` |
| TEST-09 | Health endpoints con config válida e inválida | Overrides explícitos en fixture; asserts JSON `status`, `email.configured`, `admin_email_set`; sin `?probe=1` en CI |
</phase_requirements>

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Login HTTP | API / Backend (`views/auth.py`) | — | Autenticación server-side con Flask-Login; test_client simula cookies de sesión |
| CSRF validation | API / Backend (`CSRFProtect`, Flask-WTF) | — | Tokens generados/validados en servidor; campo `csrf_token` en formularios HTML |
| Contacto + rate limit | API / Backend (`views/main.py`, `utils/rate_limit.py`) | — | Validación form, honeypot, rate limit por IP en memoria |
| Email enqueue | API / Backend (`utils/mail.py`) | — | `enqueue_message` encola en `threading.Thread`; mockeable sin SMTP |
| Health checks | API / Backend (`app.py`, `utils/mail.mail_config_status`) | — | Endpoints JSON leen config Flask + probe DB; no dependen del browser |
| CI pytest | CI/CD (GitHub Actions) | — | Ejecuta suite en runner Ubuntu; paralelo a Pyright, no sustituye type-check |

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| pytest | 9.0.3 | Runner de tests | Ya en `requirements.txt`; estándar Python [VERIFIED: PyPI, 2026-05-20] |
| pytest-flask | 1.3.0 | Fixtures Flask, `@pytest.mark.options` | Plugin oficial ecosistema Flask [CITED: github.com/pytest-dev/pytest-flask] |
| pytest-cov | 7.1.0 | Cobertura + `--cov-fail-under` | Gate ≥70% ya en `.coveragerc` [VERIFIED: fase 5] |
| Flask-WTF | ≥1.3.0 | CSRF global (`CSRFProtect`) | CSRFError → HTTP 400 por defecto [CITED: flask-wtf.readthedocs.io/en/latest/csrf/] |
| Werkzeug test_client | ≥2.3.7 (via Flask) | Cliente HTTP de integración | Cookies, redirects, multipart — incluido en Flask |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| `monkeypatch` (pytest built-in) | — | Sustituir `enqueue_message`, `smtplib`, rate limit storage | TEST-08; evitar SMTP real y side effects |
| `re` (stdlib) | — | Extraer `csrf_token` del HTML de formulario | Flujo GET→POST realista en TEST-07 |
| `flask_wtf.csrf.generate_csrf` | — | Token CSRF programático | Alternativa a parse HTML cuando no hay formulario GET previo |
| GitHub Actions `setup-python@v5` | — | Python 3.11 en CI | Mismo patrón que `type-check.yml` [VERIFIED: repo] |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Fixture `csrf_client` function-scoped | `@pytest.mark.options(WTF_CSRF_ENABLED=True)` en tests | `mark.options` funciona con fixture `app` function-scoped; **no confiar** en el `app` module-scoped de `tests/conftest.py` — CSRF off queda fijado para toda la sesión |
| Mock `enqueue_message` | Mock `threading.Thread` | Mock en `enqueue_message` es más directo: captura `Message`, `context`, `recipients` sin depender del hilo |
| Parse HTML regex | `BeautifulSoup` | Regex basta para un único `<input name="csrf_token">`; no añadir dependencia |
| Workflow único CI | Fusionar pytest + pyright | CONTEXT exige workflow **paralelo**; mantener separados |

**Installation:** Ya instalado en `requirements.txt` — no requiere paquetes nuevos.

**Version verification:** [VERIFIED: PyPI via `pip index versions`, 2026-05-20] — pytest 9.0.3, pytest-flask 1.3.0, pytest-cov 7.1.0.

## Architecture Patterns

### System Architecture Diagram

```
                    ┌─────────────────────────────────────┐
                    │         GitHub Actions PR           │
                    │  checkout → Python 3.11 → pytest    │
                    └─────────────────┬───────────────────┘
                                      │
                    ┌─────────────────▼───────────────────┐
                    │      tests/integration/             │
                    │  conftest: csrf_client, mail_capture│
                    └─────────────────┬───────────────────┘
                                      │ app.test_client()
          ┌───────────────────────────┼───────────────────────────┐
          │                           │                           │
          ▼                           ▼                           ▼
   GET /auth/login              GET /contacto                 GET /health
   POST + csrf_token            POST + csrf_token             JSON asserts
          │                           │                           │
          ▼                           ▼                           ▼
   Flask-Login session          ContactForm + CSRF           mail_config_status()
   302 redirect                 monkeypatch enqueue          DB SELECT 1
                                context=contact_form          status healthy/degraded
```

### Recommended Project Structure

```
tests/
├── conftest.py                    # app/client module-scoped, CSRF off (sin cambios)
└── integration/
    ├── conftest.py                # csrf_client, health_app, mail_capture, rate_limit reset
    ├── test_functional.py         # batería existente (12 tests) — no romper
    ├── test_http_flows.py         # TEST-07 + TEST-08: login, CSRF, contacto
    └── test_health.py             # TEST-09: /health, /health/email

.github/workflows/
├── type-check.yml                 # existente — Pyright
└── tests.yml                      # nuevo — pytest + cov gate (TEST-03)
```

### Pattern 1: Cliente con CSRF habilitado (function-scoped)

**What:** Fixture dedicada que crea app de testing y activa CSRF solo para tests que lo requieren.  
**When to use:** TEST-07; nunca modificar el `app` module-scoped global (rompería la batería funcional existente).

**Example:**

```python
# tests/integration/conftest.py
# Source: verificado localmente + flask-wtf.readthedocs.io/en/latest/csrf/
import re
import pytest
from app import create_app


@pytest.fixture
def csrf_app():
    """App function-scoped con CSRF activo (override TestingConfig)."""
    application = create_app('testing')
    application.config['WTF_CSRF_ENABLED'] = True
    yield application


@pytest.fixture
def csrf_client(csrf_app):
    return csrf_app.test_client()


def extract_csrf_token(html: str) -> str:
    """Extrae csrf_token del HTML renderizado (form.hidden_tag() / csrf_token())."""
    match = re.search(
        r'<input[^>]*name=["\']csrf_token["\'][^>]*value=["\']([^"\']+)["\']',
        html,
        re.IGNORECASE,
    )
    if not match:
        match = re.search(
            r'value=["\']([^"\']+)["\'][^>]*name=["\']csrf_token["\']',
            html,
            re.IGNORECASE,
        )
    assert match, 'csrf_token no encontrado en HTML'
    return match.group(1)
```

### Pattern 2: Flujo GET → POST con token CSRF

**What:** Simular usuario real: GET del formulario, extraer token, POST con datos + token.  
**When to use:** Login, contacto, cualquier POST HTML protegido.

**Example:**

```python
# Source: flask-wtf.readthedocs.io/en/latest/csrf/ (400 si falta token)
def test_contact_post_without_csrf_returns_400(csrf_client):
    response = csrf_client.post('/contacto', data={
        'name': 'Ana Test',
        'email': 'ana@localhost',
        'subject': 'Consulta',
        'message': 'Mensaje de prueba con longitud suficiente.',
        'website': '',
    })
    assert response.status_code == 400


def test_contact_post_with_csrf_redirects(csrf_client, monkeypatch):
    captured = []

    def fake_enqueue(msg, *, context='email'):
        captured.append({'context': context, 'recipients': list(msg.recipients)})

    monkeypatch.setattr('utils.mail.enqueue_message', fake_enqueue)

    get_resp = csrf_client.get('/contacto')
    token = extract_csrf_token(get_resp.get_data(as_text=True))

    post_resp = csrf_client.post('/contacto', data={
        'csrf_token': token,
        'name': 'Ana Test',
        'email': 'ana@localhost',
        'subject': 'Consulta',
        'message': 'Mensaje de prueba con longitud suficiente.',
        'website': '',
    })
    assert post_resp.status_code == 302
    assert captured[0]['context'] == 'contact_form'
    assert 'contact-admin@localhost' in captured[0]['recipients']
```

### Pattern 3: Login HTTP (sin CSRF en suite global; con CSRF en tests dedicados)

**What:** Verificar credenciales válidas/inválidas vía POST `/auth/login`.  
**When to use:** TEST-07.

**Example:**

```python
def test_login_valid_credentials_redirects(csrf_client):
    get_resp = csrf_client.get('/auth/login')
    token = extract_csrf_token(get_resp.get_data(as_text=True))

    response = csrf_client.post('/auth/login', data={
        'csrf_token': token,
        'username': 'admin',
        'password': 'admin123',
    })
    assert response.status_code == 302
    assert '/blog' in response.location or response.location.endswith('/blog')


def test_login_invalid_credentials_returns_200(csrf_client):
    get_resp = csrf_client.get('/auth/login')
    token = extract_csrf_token(get_resp.get_data(as_text=True))

    response = csrf_client.post('/auth/login', data={
        'csrf_token': token,
        'username': 'admin',
        'password': 'wrong-password',
    })
    assert response.status_code == 200
```

**Nota:** El fixture `logged_in_client` existente en `tests/conftest.py` hace login **sin CSRF** (TestingConfig global). Mantenerlo para `test_functional.py`; los tests TEST-07 usan `csrf_client`.

### Pattern 4: Health con overrides explícitos de config

**What:** Crear app y sobrescribir `MAIL_*` / `ADMIN_EMAIL` para escenarios deterministas.  
**When to use:** TEST-09; **obligatorio** porque `load_dotenv(override=True)` en `app.py` puede inyectar credenciales SMTP reales del `.env` local [VERIFIED: app.py:11, comportamiento observado localmente].

**Example:**

```python
@pytest.fixture
def health_app_valid():
    app = create_app('testing')
    app.config.update({
        'MAIL_USERNAME': 'smtp-user@localhost',
        'MAIL_PASSWORD': 'fake-pass-for-tests',
        'MAIL_DEFAULT_SENDER': 'smtp-user@localhost',
        'ADMIN_EMAIL': 'contact-admin@localhost',
    })
    yield app


def test_health_valid_config(health_app_valid):
    client = health_app_valid.test_client()
    response = client.get('/health')
    data = response.get_json()
    assert response.status_code == 200
    assert data['status'] == 'healthy'
    assert 'email' in data
    assert data['email']['configured'] is True
    assert data['email']['admin_email_set'] is True


def test_health_missing_admin_email(health_app_valid):
    health_app_valid.config['ADMIN_EMAIL'] = None
    client = health_app_valid.test_client()
    response = client.get('/health')
    data = response.get_json()
    assert response.status_code == 200
    # Código actual: degraded solo si SMTP no configured; sin ADMIN_EMAIL → admin_email_set=False
    assert data['email']['admin_email_set'] is False  # "equivalente" a degraded según CONTEXT


def test_health_email_misconfigured(health_app_valid):
    health_app_valid.config.update({
        'MAIL_USERNAME': None,
        'MAIL_PASSWORD': None,
        'MAIL_DEFAULT_SENDER': None,
    })
    client = health_app_valid.test_client()
    response = client.get('/health/email')
    data = response.get_json()
    assert response.status_code == 503
    assert data['status'] == 'misconfigured'
```

### Pattern 5: Workflow GitHub Actions (TEST-03)

**What:** Job único con matrix Python 3.11, instalar deps, ejecutar pytest con gate de cobertura.  
**When to use:** Cada push/PR a `main`.

**Example:**

```yaml
# .github/workflows/tests.yml
# Source: espejo de .github/workflows/type-check.yml [VERIFIED: repo]
name: Tests

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  pytest-job:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ['3.11']

    steps:
      - uses: actions/checkout@v4

      - name: Set up Python ${{ matrix.python-version }}
        uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
          cache: pip

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Run pytest with coverage gate
        run: pytest tests/ --cov --cov-fail-under=70
```

### Anti-Patterns to Avoid

- **Reutilizar `client` module-scoped para tests CSRF:** CSRF permanece desactivado; los asserts 400 nunca fallarían.
- **Confiar en `.env` para health tests:** En CI no hay `.env`; en local puede enmascarar escenarios `misconfigured`.
- **Múltiples POST a `/contacto` sin reset de rate limit:** El 4º POST devuelve 429 [VERIFIED: local].
- **Usar `?probe=1` en CI sin mock:** Intentaría conexión SMTP real (~2-10s, fallo de red).
- **Mockear solo `Mail.send`:** El flujo de contacto usa `enqueue_message` → hilo; mockear demasiado abajo no captura `context`.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Cliente HTTP de prueba | Wrapper requests manual | `app.test_client()` / fixture pytest-flask | Cookies, sesión Flask-Login, redirects ya integrados |
| Generación CSRF manual | `secrets.token_urlsafe` casero | GET formulario + `extract_csrf_token` o `generate_csrf()` | Flask-WTF firma tokens con `SECRET_KEY`; tokens caseros fallan validación |
| Captura de emails en tests | Servidor SMTP local / MailHog en CI | `monkeypatch` de `utils.mail.enqueue_message` | Cero infra externa; assert directo de `Message` y `context` |
| CI multi-Python complejo | Matrix 3.11+3.12+3.14 | Matrix `['3.11']` (Dockerfile usa 3.11) | Alineado con stack del proyecto [VERIFIED: CLAUDE.md stack] |
| Reset CSRF global en TestingConfig | Cambiar `WTF_CSRF_ENABLED=True` en `TestingConfig` | Fixture function-scoped | Rompería 12 tests funcionales y `logged_in_client` |

**Key insight:** La fase 6 extiende la infraestructura existente con fixtures **aisladas por scope**, no reconfigura el núcleo de testing de fase 4.

## Common Pitfalls

### Pitfall 1: Fuga de `.env` en tests de health

**What goes wrong:** Tests pasan en local (SMTP configurado vía `.env`) pero fallan en CI, o no detectan `misconfigured`.  
**Why it happens:** `load_dotenv(override=True)` en `app.py` antes de `create_app`.  
**How to avoid:** Fixture `health_app_*` con `app.config.update({...})` explícito tras `create_app('testing')`.  
**Warning signs:** `email.configured is True` en CI sin variables de entorno.

### Pitfall 2: Rate limit en contacto (429)

**What goes wrong:** Tests de contacto fallan intermitentemente o en orden aleatorio con 429.  
**Why it happens:** `_rate_limit_storage` es dict global en `utils/rate_limit.py`; límite 3 POST/hora por IP.  
**How to avoid:** Fixture autouse en módulo de contacto que limpia el almacén global de rate limit, o un solo POST por prueba.  
**Warning signs:** 4º POST consecutivo → 429 [VERIFIED: local].

### Pitfall 3: `@pytest.mark.options` con app module-scoped

**What goes wrong:** `WTF_CSRF_ENABLED=True` no surte efecto; POST sin token sigue pasando.  
**Why it happens:** Fixture `app` en `tests/conftest.py` es `scope='module'` con CSRF off.  
**How to avoid:** Fixture `csrf_app` function-scoped separada en `tests/integration/conftest.py`.  
**Warning signs:** Assert `status_code == 400` falla (recibe 200/302).

### Pitfall 4: Mock en sitio de import incorrecto

**What goes wrong:** `monkeypatch.setattr('utils.mail.enqueue_message', ...)` no intercepta la llamada.  
**Why it happens:** Patch debe aplicarse donde se **usa** la función, p.ej. `'views.main.enqueue_contact_email_to_admin'` o `'utils.mail.enqueue_message'` antes del POST (ambos válidos si el patch precede al request).  
**How to avoid:** Patch `'utils.mail.enqueue_message'` — es el punto final del pipeline de contacto [VERIFIED: views/main.py → utils/mail.py:247].  
**Warning signs:** `captured` vacío tras POST 302 exitoso.

### Pitfall 5: Cobertura de `utils/mail.py` omitida

**What goes wrong:** Planner espera subir cobertura de mail con tests de integración.  
**Why it happens:** `.coveragerc` omite `utils/mail.py` intencionalmente (fase 5).  
**How to avoid:** Tests de integración validan **comportamiento HTTP** y mock; no contar mail.py en gate.  
**Warning signs:** `--cov-report` muestra mail.py como omit.

### Pitfall 6: API tests rotos por CSRF global

**What goes wrong:** Tests `/api/*` empiezan a requerir CSRF token.  
**Why it happens:** Activar CSRF globalmente sin exempt.  
**How to avoid:** `csrf.exempt(api_bp)` ya registrado en `app.py:81` — no tocar; tests API usan `client` normal (CSRF off) o siguen exempt con CSRF on.  
**Warning signs:** POST API devuelve 400 inesperado.

## Code Examples

### Extracción alternativa con `generate_csrf()` (Werkzeug/Flask-WTF)

```python
# Source: context7.com/pallets-eco/flask-wtf — generate_csrf()
from flask_wtf.csrf import generate_csrf

def csrf_token_from_app(app) -> str:
    with app.app_context():
        with app.test_request_context():
            return generate_csrf()
```

Útil para POST sin GET previo; preferir GET+parse en tests de integración de formularios.

### Mock de `enqueue_message` con captura de Message

```python
# Source: utils/mail.py — firma enqueue_message(msg, *, context='email')
def test_enqueue_contact_email_to_admin(monkeypatch, csrf_client):
    captured = {}

    def fake_enqueue(msg, *, context='email'):
        captured['context'] = context
        captured['recipients'] = list(msg.recipients)
        captured['subject'] = msg.subject

    monkeypatch.setattr('utils.mail.enqueue_message', fake_enqueue)

    # ... GET /contacto, POST con csrf_token ...

    assert captured['context'] == 'contact_form'
    assert captured['recipients'] == ['contact-admin@localhost']  # TestingConfig.ADMIN_EMAIL
```

### Reset rate limit entre tests

```python
# Source: utils/rate_limit.py — _rate_limit_storage global
import pytest
from utils import rate_limit

@pytest.fixture(autouse=True)
def clear_rate_limits():
    rate_limit._rate_limit_storage.clear()
    yield
    rate_limit._rate_limit_storage.clear()
```

### API sigue funcionando con CSRF activo

```python
def test_api_status_without_csrf_token(csrf_client):
    """api_bp exempt — POST/GET JSON no requiere csrf_token."""
    response = csrf_client.get('/api/status')
    assert response.status_code == 200
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| `test_functional.py` script con `create_app('development')` | `tests/integration/test_functional.py` + pytest | Fase 4 | SQLite memoria, seed admin123 |
| CSRF desactivado globalmente en tests | CSRF off por defecto; on en fixtures dedicadas | Fase 6 (esta) | TEST-07 sin romper TEST-02 |
| Sin CI de tests | GitHub Actions pytest + cov | Fase 6 | TEST-03 |
| Email real en tests de contacto | monkeypatch enqueue_message | Fase 6 | TEST-08, CI sin secrets |

**Deprecated/outdated:**
- Script raíz `test_functional.py` como runner principal — sustituido por pytest (fase 4).

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| — | *(vacío — claims verificados en repo o docs oficiales)* | — | — |

## Open Questions

1. **¿Assert `degraded` o `admin_email_set=False` cuando falta ADMIN_EMAIL pero SMTP sí está configurado?**
   - What we know: `app.py:140` usa `configured` (SMTP), no `admin_email_set`, para `overall` [VERIFIED: app.py].
   - What's unclear: Si el usuario quiere cambiar la lógica de health o solo testear el campo.
   - Recommendation: Assert `admin_email_set is False` como "equivalente" (CONTEXT lo permite); no cambiar código de producción en fase 6 salvo bug confirmado.

2. **¿Nombre del workflow: `tests.yml` vs `pytest.yml`?**
   - Recommendation: `tests.yml` (CONTEXT menciona ambos; alinear con job name "Tests").

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python 3.11 | CI matrix, Dockerfile | ✓ | 3.11.15 (.venv) | — |
| pytest + plugins | TEST-03, todos los tests | ✓ | pytest 8.3.5 (.venv), PyPI 9.0.3 | `pip install -r requirements.txt` |
| GitHub Actions | TEST-03 CI | ✓ (repo en GitHub) | ubuntu-latest | — |
| SMTP real | Tests fase 6 | ✗ (no necesario) | — | Mock `enqueue_message` |
| `.env` / secrets CI | Mail, SECRET_KEY | ✗ en CI | — | `TestingConfig` + overrides en fixtures |
| PostgreSQL | Tests | ✗ (no necesario) | — | SQLite `:memory:` en TestingConfig |

**Missing dependencies with no fallback:**
- Ninguno — fase 6 es code/config + GitHub Actions.

**Missing dependencies with fallback:**
- SMTP → mock `enqueue_message` (locked decision TEST-08).

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|------------------|
| V2 Authentication | yes | Tests verifican login válido/inválido; Flask-Login sesión |
| V3 Session Management | yes | Cookie de sesión vía test_client; logout en batería funcional |
| V4 Access Control | parcial | Login admin cubierto en batería funcional; fase 6 no añade admin ACL nuevos |
| V5 Input Validation | yes | ContactForm validators; CSRF 400 sin token |
| V6 Cryptography | no (tests) | CSRF tokens firmados por Flask-WTF — no testear crypto directamente |

### Known Threat Patterns for Flask + CSRF

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| CSRF en POST HTML | Tampering | Flask-WTF CSRFProtect devuelve HTTP 400 sin token [CITED: flask-wtf docs] |
| Credential stuffing en login | Spoofing | Tests de credenciales inválidas → 200 sin sesión |
| Spam en contacto | DoS | Rate limit HTTP 429 — prueba opcional; reset en fixture |
| SMTP credential leak en CI | Information Disclosure | Mock enqueue; no secrets en workflow |
| API CSRF bypass | Tampering | `csrf.exempt(api_bp)` documentado; API usa JSON, no formularios |

## Sources

### Primary (HIGH confidence)
- Código repo: `app.py`, `views/auth.py`, `views/main.py`, `utils/mail.py`, `config/config.py`, `tests/conftest.py`, `.github/workflows/type-check.yml`, `.coveragerc`, `pytest.ini` [VERIFIED: lectura directa]
- Ejecución local test_client CSRF/health/rate-limit [VERIFIED: 2026-05-20]
- Flask-WTF CSRF — https://flask-wtf.readthedocs.io/en/latest/csrf/ (400 default, csrf_token field name)
- pytest-flask `@pytest.mark.options` — https://github.com/pytest-dev/pytest-flask/blob/master/docs/features.rst
- Context7 `/pallets-eco/flask-wtf` — `generate_csrf()`, token en `g.csrf_token` / `session['csrf_token']`

### Secondary (MEDIUM confidence)
- PyPI `pip index versions` — pytest 9.0.3, pytest-flask 1.3.0, pytest-cov 7.1.0 (2026-05-20)
- `.planning/phases/04-infraestructura-pytest/04-RESEARCH.md` — pitfall CSRF fase 6, patrones conftest

### Tertiary (LOW confidence)
- Ninguno — no se usaron claims no verificados.

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — PyPI + requirements.txt + docs oficiales
- Architecture: HIGH — verificado en código y ejecución local
- Pitfalls: HIGH — rate limit, .env leak, CSRF scope reproducidos localmente

**Research date:** 2026-05-20  
**Valid until:** 2026-06-20 (stack estable; revisar si se actualiza Flask-WTF major)
