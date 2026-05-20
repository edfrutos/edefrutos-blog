# Phase 5: Cobertura unitaria — Research

**Researched:** 2026-05-20  
**Domain:** pytest unit tests + pytest-cov + Flask models/utils aislados  
**Confidence:** HIGH

## Summary

La fase 5 añade la primera batería **unitaria** sobre la infraestructura pytest de la fase 4. Hoy existen `tests/conftest.py` (fixtures **module-scoped** para integración), `pytest.ini` mínimo y 12 tests HTTP en `tests/integration/test_functional.py`; **no hay** `tests/unit/` ni `.coveragerc`. Los módulos objetivo son pequeños (~384 LOC ejecutables en alcance) pero con dependencias heterogéneas: SQLAlchemy (`User`, `Post.create_slug`), Pillow (`image_helpers`), regex puro (`markdown_helpers`) y estado global + Flask `request` (`rate_limit`).

La decisión arquitectónica clave es separar scopes de fixtures: integración mantiene fixtures module-scoped en el conftest raíz; tests unitarios definen en `tests/unit/conftest.py` un fixture `app` function-scoped con BD en memoria por prueba. Para `rate_limit`, usar mock de tiempo y request sin cliente HTTP (patrón verificado localmente). Para tokens de User, evitar freezegun manipulando `reset_token_expires` en el modelo.

**Primary recommendation:** Crear `tests/unit/models/` y `tests/unit/utils/` con `tests/unit/conftest.py` (fixtures function-scoped); configurar `.coveragerc` con `source = models, utils`, `omit` de `mail.py`/`wxr.py`/`logging_config.py` y `fail_under = 70`; gate con `pytest tests/ --cov --cov-report=term-missing --cov-fail-under=70`.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

#### Alcance de cobertura (TEST-06)
- Medir solo `models/` y `utils/` con umbral **≥70%** en `pytest --cov`
- Excluir de obligación de cobertura: `utils/mail.py`, `utils/wxr.py`, `utils/logging_config.py` (integración/fase 6 o deuda TYPE-06)

#### Models (TEST-04)
- `User`: `set_password`/`check_password`, `generate_reset_token`/`verify_reset_token`/`clear_reset_token`, `can_login`, `to_dict`, `create_user`
- `Post`: `create_slug`, `tag_list`, `featured_image_url` (manual + markdown), `publish`/`unpublish`, `to_dict`

#### Utils (TEST-05)
- `markdown_helpers`: extracción primera imagen Markdown
- `image_helpers`: `optimize_image_bytes_for_upload` tamaño/formato
- `rate_limit`: ventana y máximo de llamadas (sin HTTP)

#### Fixtures
- Tests unitarios: `app` **function-scoped** + BD `:memory:` por prueba (no reutilizar module-scoped de integration)
- Reutilizar constantes de `tests/conftest.py` donde aplique

### Claude's Discretion

- 2–3 PLAN.md (models / utils / coverage gate)
- `.coveragerc` vs flags solo en `pytest.ini`
- `freezegun` vs `unittest.mock` para `rate_limit` y tokens con tiempo

### Deferred Ideas (OUT OF SCOPE)

- CI pytest en PRs (fase 6)
- Tests HTTP nuevos
- Cobertura de `views/`, `mail.py`, `wxr.py` (no requeridos para TEST-05/06)
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| TEST-04 | Models (`User`, `Post`) con tests de métodos críticos | Fixtures function-scoped + casos por método en `tests/unit/models/`; `create_slug` requiere app context y BD |
| TEST-05 | Utils (`markdown_helpers`, `image_helpers`, `rate_limit`) aislados | Tests puros en `tests/unit/utils/`; mock de `time`/`request` para rate_limit; Pillow in-memory para image_helpers |
| TEST-06 | Cobertura ≥70% en `models/` y `utils/` | `.coveragerc` con `omit` de utils excluidos + `fail_under=70`; comando gate documentado |
</phase_requirements>

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Lógica de dominio User/Post | Database / ORM (`models/`) | Dev tooling (fixtures pytest) | Métodos viven en modelos SQLAlchemy; tests usan BD en memoria vía factory |
| Extracción Markdown / optimización imagen | API / Backend (`utils/`) | Dev tooling (tests unitarios) | Funciones puras o casi puras; sin HTTP |
| Rate limiting por IP | API / Backend (`utils/rate_limit.py`) | Dev tooling (mock request/time) | Decorador lee `flask.request`; se prueba sin cliente HTTP mockeando dependencias |
| Medición de cobertura | Dev tooling (coverage.py / pytest-cov) | — | Plugin orquesta medición; no es lógica de aplicación |
| Fixtures de app/BD | Dev tooling (`tests/unit/conftest.py`) | API / Backend (`create_app`, `TestingConfig`) | conftest invoca factory; config ya existe en fase 4 |

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| pytest | 9.0.3 | Runner, fixtures, asserts | Ya en `requirements.txt`; 12 tests integration pasan [VERIFIED: pytest 8.3.5 en .venv, PyPI 9.0.3 actual] |
| pytest-cov | 7.1.0 | Plugin coverage.py | Ya en requirements; `--cov-fail-under` integrado [CITED: pytest-cov CHANGELOG / Context7] |
| coverage.py | (transitive) | Medición omit/fail_under | Config nativa en `.coveragerc` [CITED: https://coverage.readthedocs.io/en/latest/config.html] |
| Pillow | ≥10.0.0 | Bytes JPEG/PNG/RGBA in-memory | Ya en proyecto; usado en integration uploads |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| unittest.mock | stdlib | `patch` de `time.time`, `request` | **Recomendado** para `rate_limit` [VERIFIED: patrón probado en repo] |
| freezegun | 1.5.5 | Congelar `datetime.now` | **Opcional** — no necesario si se manipula `reset_token_expires` manualmente en tests User |
| pytest-flask | 1.3.0 | Fixtures Flask | Solo si se reutiliza en unit; **no obligatorio** en unit (fixtures manuales bastan) |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| `.coveragerc` | Solo flags `--cov` en `pytest.ini` | Flags en CLI funcionan, pero `omit`/`fail_under`/`source` son más legibles y estables en `.coveragerc` [CITED: coverage config reference] |
| `unittest.mock` para rate_limit | `freezegun` | freezegun no congela `time.time()` de forma idiomática; mock es más directo para deque de timestamps |
| Manipular `reset_token_expires` | `freezegun` en User | Manipulación directa evita dependencia extra; freezegun útil solo si se añaden muchos tests temporales |
| `app.test_request_context()` | Mock de `request` | Request context es válido pero acopla a Flask; mock mantiene tests más aislados (locked: sin HTTP) |

**Installation (ya presente salvo freezegun opcional):**

```bash
pip install -r requirements.txt
# Opcional solo si el plan elige freezegun:
pip install "freezegun>=1.5"
```

**Version verification:** [VERIFIED: PyPI via `pip index versions`, 2026-05-20] — pytest-cov 7.1.0, freezegun 1.5.5.

## Architecture Patterns

### System Architecture Diagram

```
Developer
    │
    ▼
pytest tests/unit/  ──discover──►  tests/unit/models/test_*.py
    │                              tests/unit/utils/test_*.py
    │                                      │
    │                              function-scoped fixtures
    ▼                                      ▼
tests/unit/conftest.py          tests/conftest.py (constantes ADMIN_*)
    │                                      │
    ├── create_app('testing') por prueba     │
    ├── app.app_context()                  │
    └── db.session (Post/User CRUD)        │
                │                          │
                ▼                          ▼
         models/user.py              utils/markdown_helpers.py  (puro)
         models/post.py              utils/image_helpers.py     (Pillow)
                                     utils/rate_limit.py        (mock time+request)
                │
                ▼
         SQLite :memory: (StaticPool, aislado por prueba)
                │
                ▼
pytest --cov  ──►  coverage.py  ──►  reporte ≥70%
                      │
                      ├── source: models, utils
                      └── omit: mail.py, wxr.py, logging_config.py
```

### Recommended Project Structure

```
tests/
├── conftest.py                 # module-scoped: integration (sin cambiar scope)
├── integration/
│   └── test_functional.py
└── unit/
    ├── conftest.py             # function-scoped app, db_session, helpers
    ├── models/
    │   ├── __init__.py
    │   ├── test_user.py        # TEST-04 User
    │   └── test_post.py        # TEST-04 Post
    └── utils/
        ├── __init__.py
        ├── test_markdown_helpers.py
        ├── test_image_helpers.py
        └── test_rate_limit.py

.coveragerc                       # source, omit, fail_under=70
pytest.ini                        # sin --cov en addopts (gate explícito)
```

### Pattern 1: Fixtures function-scoped para unit (separadas de integration)

**What:** `tests/unit/conftest.py` redefine `app`/`db_session` con `scope='function'`.  
**When to use:** Todos los tests en `tests/unit/`.  
**Why:** Locked decision — evita contaminación entre tests y no comparte BD con batería module-scoped.

```python
# Composición: fase 4 conftest + locked decision function-scoped
# Source: https://flask.palletsprojects.com/en/stable/testing/
import pytest
from app import create_app
from models import db
from tests.conftest import ADMIN_USERNAME, ADMIN_PASSWORD  # reutilizar constantes

@pytest.fixture
def app():
    """App Flask aislada por prueba — SQLite :memory: fresco."""
    application = create_app('testing')
    yield application

@pytest.fixture
def db_session(app):
    """Contexto de app + sesión SQLAlchemy por prueba."""
    with app.app_context():
        yield db
```

**Nota pytest:** Fixtures en `tests/unit/conftest.py` **solo aplican** a tests bajo `tests/unit/`; `tests/integration/` sigue usando fixtures module-scoped del conftest raíz [CITED: pytest conftest hierarchy].

### Pattern 2: Tests de modelos con factory y BD

**What:** Instanciar vía `User.create_user()` / `Post(...)`, persistir con `db.session`.  
**When to use:** TEST-04, especialmente `Post.create_slug` (consulta unicidad).

```python
# Source: models/user.py, models/post.py [VERIFIED: codebase]
def test_create_user_hashes_password(db_session):
    plain = PLAIN_PASSWORD  # constante local de la prueba, no literal en docs
    user = User.create_user('alice', 'alice@localhost', plain, is_approved=True)
    db_session.session.add(user)
    db_session.session.commit()
    assert user.check_password(plain)
    assert not user.check_password(OTHER_PASSWORD)

def test_create_slug_unique(db_session):
    from models.post import Post
    from models.user import User

    author = User.create_user('author', 'a@localhost', 'pw', is_approved=True)
    db_session.session.add(author)
    db_session.session.commit()

    slug1 = Post.create_slug('Hello World')
    post = Post(title='Hello World', content='body', slug=slug1, user_id=author.id)
    db_session.session.add(post)
    db_session.session.commit()

    slug2 = Post.create_slug('Hello World')
    assert slug2 == 'hello-world-1'
```

### Pattern 3: User tokens sin freezegun

**What:** Probar expiración asignando `reset_token_expires` manualmente.  
**When to use:** `verify_reset_token` casos válido/expirado/incorrecto.

```python
from datetime import datetime, timedelta, timezone

def test_verify_reset_token_expired(db_session):
    user = User.create_user('u', 'u@localhost', 'pw')
    token = user.generate_reset_token()
    user.reset_token_expires = datetime.now(timezone.utc) - timedelta(seconds=1)
    assert user.verify_reset_token(token) is False
```

### Pattern 4: rate_limit sin HTTP (mock verificado)

**What:** Decorar función dummy; mockear `request` y `time.time`; limpiar `_rate_limit_storage` entre tests.  
**When to use:** TEST-05 rate_limit.

```python
# Source: utils/rate_limit.py [VERIFIED: ejecución local — TooManyRequests en 3ª llamada]
import pytest
from unittest.mock import MagicMock, patch
from werkzeug.exceptions import TooManyRequests
from utils import rate_limit as rl

@pytest.fixture(autouse=True)
def clear_rate_limit_storage():
    rl._rate_limit_storage.clear()
    yield
    rl._rate_limit_storage.clear()

def test_rate_limited_blocks_after_max():
    @rl.rate_limited(max_calls=2, period=60)
    def handler():
        return 'ok'

    mock_request = MagicMock()
    mock_request.method = 'POST'
    mock_request.remote_addr = '203.0.113.1'

    with patch.object(rl, 'time') as mock_time, patch.object(rl, 'request', mock_request):
        mock_time.time.side_effect = [1000.0, 1001.0, 1002.0]
        assert handler() == 'ok'
        assert handler() == 'ok'
        with pytest.raises(TooManyRequests):
            handler()

def test_rate_limited_skips_non_post():
    @rl.rate_limited(max_calls=1, period=60)
    def handler():
        return 'ok'

    mock_request = MagicMock()
    mock_request.method = 'GET'

    with patch.object(rl, 'request', mock_request):
        for _ in range(5):
            assert handler() == 'ok'
```

### Pattern 5: image_helpers con Pillow in-memory

**What:** Generar bytes RGB/RGBA/LA/P; assert JPEG y tamaño ≤ `max_bytes`.  
**When to use:** TEST-05 image_helpers.

```python
import io
from PIL import Image
from utils.image_helpers import optimize_image_bytes_for_upload

def _jpeg_bytes(w, h, mode='RGB', color=(100, 150, 200)):
    img = Image.new(mode, (w, h), color=color if mode == 'RGB' else None)
    buf = io.BytesIO()
    img.save(buf, format='PNG' if mode == 'RGBA' else 'JPEG')
    return buf.getvalue()

def test_optimize_returns_jpeg_under_limit():
    raw = _jpeg_bytes(2000, 1500)
    out = optimize_image_bytes_for_upload(raw, max_bytes=200_000)
    assert out.startswith(b'\xff\xd8')  # JPEG magic
    assert len(out) <= 200_000
```

### Pattern 6: Configuración pytest-cov (.coveragerc recomendado)

**What:** Archivo `.coveragerc` en raíz; gate explícito en comando/documentación.  
**When to use:** TEST-06.

```ini
# .coveragerc — Source: https://coverage.readthedocs.io/en/latest/config.html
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
precision = 1
exclude_lines =
    pragma: no cover
    if TYPE_CHECKING:

[html]
directory = htmlcov
```

```ini
# pytest.ini — NO añadir --cov a addopts (tests rápidos en dev)
[pytest]
testpaths = tests
addopts = -ra
```

**Comando gate TEST-06:**

```bash
pytest tests/ --cov --cov-report=term-missing --cov-fail-under=70
```

`--cov-fail-under` lee también `fail_under` de `.coveragerc` si no se pasa flag [CITED: pytest-cov CHANGELOG]. Usar `--no-cov-on-fail` opcional en CI fase 6 para no reportar cobertura parcial si fallan tests [CITED: Context7 pytest-cov].

### Anti-Patterns to Avoid

- **Reutilizar `app` module-scoped en unit:** Contamina estado SQLAlchemy y rompe aislamiento (locked: function-scoped).
- **`test_client()` para rate_limit:** Acopla a HTTP; CONTEXT exige prueba sin HTTP.
- **Olvidar limpiar `_rate_limit_storage`:** Estado global persiste entre tests → falsos positivos/negativos.
- **Medir cobertura incluyendo mail/wxr/logging:** Infla denominador y impide alcanzar 70% sin tests de integración pesados.
- **Poner `--cov` permanente en `addopts`:** Ralentiza cada `pytest` local; reservar para gate/README/CI.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Medición de cobertura | Scripts custom contando líneas | pytest-cov + coverage.py | omit, fail_under, HTML, integración CI |
| Cliente HTTP para rate_limit | Requests contra `/contact` | mock `request` + `time.time` | Locked: sin HTTP; más rápido y determinista |
| Imágenes en disco para unit | Fixtures PNG en repo | Pillow + `BytesIO` | Patrón ya usado en integration [VERIFIED: 04-PATTERNS.md] |
| Reloj propio en rate_limit | Wrapper de tiempo custom | `unittest.mock.patch.object(rl, 'time')` | Verificado en repo |
| BD de prueba compartida | SQLite file temp manual | `create_app('testing')` function-scoped | StaticPool + :memory: por instancia de app |

**Key insight:** El alcance es acotado (~384 LOC en scope); el riesgo principal no es volumen sino **configuración de cobertura** (omit correcto) y **aislamiento de fixtures/state** (rate_limit global, scope de app).

## Inventario de LOC en alcance (TEST-06)

| Módulo | LOC | Cobertura requerida | Notas cobertura |
|--------|-----|------------------|-----------------|
| `models/user.py` | 130 | TEST-04 | `__repr__`, propiedades `full_name`/`avatar_url` fáciles de cubrir |
| `models/post.py` | 137 | TEST-04 | `increment_views` no listado — una prueba o `# pragma: no cover` si bloquea gate |
| `models/__init__.py` | 18 | indirecto | Cubierto al llamar `create_app` en fixtures |
| `utils/markdown_helpers.py` | 18 | TEST-05 | 100% alcanzable con 4–5 casos |
| `utils/image_helpers.py` | 43 | TEST-05 | Cubrir modos RGBA/LA/P vía `_to_rgb` indirecto |
| `utils/rate_limit.py` | 38 | TEST-05 | Rama GET + ventana expirada (`popleft`) |
| **Total en scope** | **~384** | | **≥70% → ~269 líneas** |
| `utils/mail.py` | 247 | omit | TYPE-06 / fase 6 |
| `utils/wxr.py` | 176 | omit | fase 6 |
| `utils/logging_config.py` | 68 | omit | deuda TYPE-06 |

## Common Pitfalls

### Pitfall 1: Scope de fixture incorrecto en unit

**What goes wrong:** Tests unitarios heredan `app` module-scoped del conftest raíz si no hay override en `tests/unit/conftest.py`.  
**Why it happens:** pytest resuelve fixtures del conftest más cercano; sin `tests/unit/conftest.py`, usa el raíz.  
**How to avoid:** Crear `tests/unit/conftest.py` con `app` y `db_session` function-scoped **antes** de escribir tests.  
**Warning signs:** Orden de ejecución altera resultados; slugs duplicados entre tests.

### Pitfall 2: Estado global en rate_limit

**What goes wrong:** Test de bloqueo pasa solo en aislamiento; suite completa falla intermitente.  
**Why it happens:** `_rate_limit_storage` es dict module-level [VERIFIED: utils/rate_limit.py:11].  
**How to avoid:** Fixture `autouse=True` que hace `.clear()` antes y después.  
**Warning signs:** IP `'unknown'` compartida cuando `remote_addr` es None.

### Pitfall 3: omit incompleto en cobertura

**What goes wrong:** `--cov=utils` incluye mail/wxr/logging; fail_under 70% inalcanzable sin tests SMTP/WXR.  
**Why it happens:** omit no configurado; pytest-cov mide todo el paquete.  
**How to avoid:** `.coveragerc` con los tres archivos en `omit` (locked).  
**Warning signs:** Reporte lista cientos de líneas missing en `mail.py`.

### Pitfall 4: Post.create_slug sin app context

**What goes wrong:** `RuntimeError: Working outside of application context` en `cls.query`.  
**Why it happens:** `create_slug` usa SQLAlchemy query [VERIFIED: models/post.py:133].  
**How to avoid:** Siempre usar fixture `db_session`/`app` con `app.app_context()`.  
**Warning signs:** Fallo solo en prueba de slug, resto de Post OK.

### Pitfall 5: featured_image_url — ramas manual vs markdown

**What goes wrong:** Solo se prueba setter manual; rama `extract_first_markdown_image_url` sin cubrir.  
**Why it happens:** Property delega a markdown si no hay URL manual [VERIFIED: models/post.py:84-88].  
**How to avoid:** Tests separados: `_manual_featured_image_url` set vs content con `![alt](url)`.  
**Warning signs:** markdown_helpers al 100% pero post.py missing en property.

### Pitfall 6: Token User — comparación timezone-naive

**What goes wrong:** `verify_reset_token` falla en tests por mezclar datetimes naive/aware.  
**Why it happens:** Modelo usa `datetime.now(timezone.utc)` [VERIFIED: models/user.py:87,94].  
**How to avoid:** Asignar expiración con `timezone.utc`; evitar `datetime.utcnow()` en tests.  
**Warning signs:** Token recién generado reportado como expirado.

### Pitfall 7: clean_avatar_uploads autouse module-scoped

**What goes wrong:** Fixture de integration limpia avatars para toda la sesión pytest incluyendo unit (innecesario).  
**Why it happens:** `autouse=True, scope='module'` en conftest raíz [VERIFIED: tests/conftest.py:71].  
**How to avoid:** Aceptable (no rompe unit); si molesta, mover cleanup solo a `tests/integration/conftest.py` en plan de refactor menor.  
**Warning signs:** Ninguno crítico para fase 5.

## Code Examples

### markdown_helpers — casos mínimos

```python
from utils.markdown_helpers import extract_first_markdown_image_url

def test_extract_none_for_empty():
    assert extract_first_markdown_image_url(None) is None
    assert extract_first_markdown_image_url('   ') is None

def test_extract_first_image():
    md = 'Text\n![alt](/static/uploads/a.jpg)\nMore'
    assert extract_first_markdown_image_url(md) == '/static/uploads/a.jpg'
```

### Mapa de tests TEST-04 (checklist planner)

| Método | Casos sugeridos |
|--------|-----------------|
| `set_password` / `check_password` | correcta, incorrecta |
| `generate_reset_token` | token no vacío, expires ~+1h |
| `verify_reset_token` | válido, token wrong, expirado |
| `clear_reset_token` | campos None tras clear |
| `can_login` | approved+active, !approved, !active |
| `to_dict` | con/sin `include_email` |
| `create_user` | kwargs `is_admin`, defaults |
| `create_slug` | normalización, unicidad `-1` |
| `tag_list` | vacío, espacios, comas |
| `featured_image_url` | manual, markdown, ninguno |
| `publish` / `unpublish` | flags + `published_at` |
| `to_dict` | con/sin `include_content`, author presente |

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Sin tests unitarios | `tests/unit/` por capa | Fase 5 (planned) | Cobertura models/utils medible |
| pytest-cov instalado sin config | `.coveragerc` + gate | Fase 5 | TEST-06 enforceable |
| Solo integration module-scoped | Dual conftest scopes | Fase 5 | Unit aislado, integration stateful |
| freezegun hipotético | mock time + manipular expires | Fase 5 research | Sin dependencia extra por defecto |

**Deprecated/outdated:**
- Ejecutar cobertura manual sin `omit` sobre todo `utils/`
- Probar rate_limit vía POST HTTP a `/contact` en fase 5 (reservado fase 6 TEST-07)

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Manipular `reset_token_expires` basta para tests de expiración sin freezegun | Pattern 3 | Bajo — patrón estándar ORM |
| A2 | `tests/unit/conftest.py` override de `app` impide herencia module-scoped del raíz | Pattern 1 | Medio — verificar con `pytest --fixtures tests/unit` |
| A3 | `increment_views` puede omitirse o cubrirse con una prueba para no bloquear gate | LOC inventory | Medio — ~4 líneas; añadir una prueba es trivial |

**Si A2 falla:** Renombrar fixture integration a `integration_app` o mover integration conftest a subdirectorio.

## Open Questions

1. **¿Añadir freezegun a requirements.txt?**
   - What we know: Opcional en discretion; mock + manipulación de expires cubren casos locked.
   - Recommendation: **No añadir** salvo que el executor prefiera API más legible en tests temporales futuros.

2. **¿Gate de cobertura solo `tests/unit/` o `tests/` completo?**
   - What we know: Integration no ejecuta mucho código de mail/wxr; models/utils se ejercitan parcialmente en HTTP.
   - Recommendation: **`pytest tests/`** — numerador más alto, refleja cobertura real del repo; omit excluye archivos fuera de alcance.

3. **¿Mover `clean_avatar_uploads` a integration/conftest?**
   - What we know: autouse module en raíz afecta toda la sesión.
   - Recommendation: Opcional en plan coverage gate; no bloqueante para TEST-04–06.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | pytest, Flask | ✓ | 3.14.3 (.venv) / 3.11 Docker | `.venv` del proyecto |
| pytest | TEST-04–06 | ✓ | 8.3.5 (.venv) | `pip install -r requirements.txt` |
| pytest-cov | TEST-06 | ✓ | en requirements | — |
| Pillow | image_helpers tests | ✓ | en requirements | — |
| SQLite | TestingConfig | ✓ | stdlib | — |
| freezegun | opcional User time | ✓ (PyPI) | 1.5.5 | mock / manipular expires |

**Missing dependencies with no fallback:** Ninguno.

**Missing dependencies with fallback:** freezegun → stdlib mock (recomendado).

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|------------------|
| V2 Authentication | yes (password, tokens) | bcrypt vía Flask-Bcrypt; tests verifican hash/check, no plaintext en asserts |
| V3 Session Management | no (unit sin sesión) | — |
| V4 Access Control | parcial (`can_login`) | Flags `is_approved`/`is_active` |
| V5 Input Validation | parcial (markdown URL) | Tests de entrada vacía/malformada |
| V6 Cryptography | yes (password hash) | No reimplementar; probar comportamiento de `set_password` |

### Known Threat Patterns for Flask + unit tests

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Credenciales reales en tests | Information Disclosure | Reutilizar constante `ADMIN_PASSWORD` de `tests/conftest.py`; git-secrets activo |
| Tokens predecibles en tests | Spoofing | Usar tokens generados por `generate_reset_token`; no hardcodear secrets largos reales |
| Rate limit bypass en prod | DoS | Tests verifican límite; implementación real sigue en decorator |

## Sources

### Primary (HIGH confidence)
- `models/user.py`, `models/post.py`, `utils/*.py` — inventario métodos y LOC [VERIFIED: codebase read]
- `tests/conftest.py`, `pytest.ini` — estado fase 4 [VERIFIED: codebase read]
- `.planning/phases/04-infraestructura-pytest/04-01-SUMMARY.md`, `04-02-SUMMARY.md` — infra pytest lista
- https://coverage.readthedocs.io/en/latest/config.html — source, omit, fail_under
- `/pytest-dev/pytest-cov` (Context7) — `--cov-fail-under`, `--no-cov-on-fail`
- Ejecución local rate_limit mock — `TooManyRequests` en 3ª llamada [VERIFIED: 2026-05-20]

### Secondary (MEDIUM confidence)
- PyPI `pip index versions` — pytest-cov 7.1.0, freezegun 1.5.5
- https://flask.palletsprojects.com/en/stable/testing/ — app context, patrones de prueba

### Tertiary (LOW confidence)
- Ninguno usado para decisiones locked

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — dependencias ya en requirements; versiones verificadas PyPI
- Architecture: HIGH — patrón dual conftest + mock rate_limit verificado en repo
- Pitfalls: HIGH — derivados de código fuente y ejecución local

**Research date:** 2026-05-20  
**Valid until:** 2026-06-20 (revisar si pytest 10.x o cambios en models)
