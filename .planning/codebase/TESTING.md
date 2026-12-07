# Testing Patterns

**Analysis Date:** 2026-12-06 (sustituye al análisis del 2026-05-20, anterior a pytest)

## Framework

- **Runner:** pytest (`pytest.ini`, `testpaths = tests`)
- **Cobertura:** pytest-cov con `.coveragerc` — alcance `models/` y `utils/`, excluidos
  `utils/mail.py`, `utils/wxr.py`, `utils/logging_config.py`; umbral **70 %**
- **E2E:** pytest-playwright (Chromium)
- **Benchmarks:** pytest-benchmark
- Todo en `requirements.txt` (no hay requirements de desarrollo separados)

## Comandos

```bash
pytest                                                   # unit + integración (por defecto)
pytest tests/ --cov --cov-report=term-missing --cov-fail-under=70   # = CI tests.yml
pytest tests/unit/                                       # solo unitarios
pytest -o addopts="-ra" -m e2e tests/e2e/ -v             # navegador (requiere: playwright install chromium)
TEST_DATABASE_URL=postgresql+psycopg://… \
  pytest -o addopts="-ra" -m postgresql tests/integration/test_postgresql.py -v
pytest -o addopts="-ra" -m benchmark tests/benchmarks/ -v
ANTHROPIC_API_KEY=… \
  pytest -o addopts="-ra" -m anthropic_live tests/integration/test_ai_anthropic_live.py -v  # gasta tokens
```

`addopts` excluye los marcadores `e2e`, `postgresql`, `benchmark` y `anthropic_live`; para ejecutarlos hay que
anularlo con `-o addopts="-ra"`.

## Inventario (2026-12-06)

| Grupo | Ubicación | Tests | Por defecto |
|---|---|---|---|
| Unitarios | `tests/unit/` (`models/`, `utils/`, `views/`, `templates/`, raíz) | 176 | Sí |
| Integración HTTP | `tests/integration/` | 30 | Sí |
| E2E navegador | `tests/e2e/` | 6 | No (`e2e`) |
| PostgreSQL | `tests/integration/test_postgresql.py` | 3 | No (`postgresql`, y skip sin `TEST_DATABASE_URL`) |
| Benchmarks | `tests/benchmarks/` | 4 | No (`benchmark`) |
| IA real (humo) | `tests/integration/test_ai_anthropic_live.py` | 2 | No (`anthropic_live`, y skip sin `ANTHROPIC_API_KEY`) |

Ejecución por defecto: **328 passed, 15 deselected** (2026-12-07).

## Organización y fixtures

Cada nivel tiene su `conftest.py`; los de nivel inferior sobrescriben fixtures del raíz.

| conftest | Ámbito | Fixtures |
|---|---|---|
| `tests/conftest.py` | `module` | `app` (`create_app('testing')`: SQLite en memoria, CSRF off), `client`, `db_session`, `admin_user`, `logged_in_client`; `clean_avatar_uploads` autouse |
| `tests/unit/conftest.py` | `function` | Redefine `app`, `db_session`, `admin_user` (devuelve el **id** para evitar `DetachedInstanceError`) y `logged_in_client`: BD fresca por prueba |
| `tests/integration/conftest.py` | `function` | `csrf_app`/`csrf_client` (CSRF activo), helper `extract_csrf_token(html)`, `clear_rate_limits` autouse |
| `tests/e2e/conftest.py` | `session` | `e2e_app` con CSRF, servidor local efímero y `base_url` para Playwright |

- `tests/helpers/`: `benchmark_seed.py` (datos para benchmarks), `pg_app.py` (app contra PostgreSQL).
- Credenciales: `ADMIN_USERNAME = 'admin'`, `ADMIN_PASSWORD = 'admin123'` en `tests/conftest.py`,
  sembradas por `_seed_admin()` porque `create_app('testing')` permite la contraseña por defecto
  (`ADMIN_SEED_ALLOW_DEFAULT_PASSWORD`).
- `test_functional.py` en la raíz es un **wrapper deprecado** que redirige a
  `tests/integration/test_functional.py`.

## Patrones habituales

- **Peticiones HTTP:** `client.get/post(...)`, `follow_redirects=True` cuando interesa el flash
  final; aserciones sobre `status_code` y `response.data.decode()`.
- **Configuración puntual:** `monkeypatch.setitem(app.config, ...)`, nunca asignar atributos de la
  app directamente; `monkeypatch.setenv/delenv` para variables de entorno.
- **Dependencias externas:** `monkeypatch.setattr('utils.mail.send_…', ...)` y
  `utils.mail.mail_config_status` para no enviar email; Redis solo si `REDIS_URL`.
- **Funciones puras antes que apps reales:** cuando una decisión depende del entorno (p. ej.
  `_admin_seed_allows_default_password`), se extrae y se prueba la función en lugar de crear
  `create_app('production')`, que escribiría en `instance/app.db`.
- **Plantillas/SEO:** se renderiza la ruta y se comprueban fragmentos del HTML (canonical,
  hreflang, JSON-LD) o se llama al helper de `utils/` directamente.
- **IA (`utils/ai/`):** ningún test de la suite por defecto llama a la API real ni gasta.
  `TestingConfig` deja la IA desactivada (`AI_PROVIDER='none'`). Para lógica que consume la IA,
  usar `FakeProvider` (`utils.ai.fake`): `queue_text`/`queue_structured`/`queue_error` y `calls`;
  se registra en una app con `AI_PROVIDER='fake'` + `init_ai(app, allow_fake=True)`.
  `AnthropicProvider` se prueba con `httpx2.MockTransport` (SSE y JSON grabados) pasando
  `http_client=anthropic.DefaultHttpxClient(transport=...)`; ver `test_ai_anthropic_provider.py`.
  El registro `ai.call` se comprueba con `structlog.testing.capture_logs()`.
  Las rutas SSE (`/admin/post/ai/stream`) se prueban leyendo el cuerpo y separando eventos por
  línea en blanco; la desconexión del navegador se simula con `buffered=False` y
  `response.close()` tras el primer fragmento. El E2E usa el fixture `fake_ai` de `tests/e2e/conftest.py`.
- **Imágenes:** generadas en memoria con Pillow y subidas como `multipart/form-data`;
  `clean_avatar_uploads` deja `static/uploads/avatars/` como estaba.

## CI

| Workflow | Disparadores | Qué ejecuta |
|---|---|---|
| `tests.yml` | PR y push a `main`, manual | `pytest tests/ --cov … --cov-fail-under=70` |
| `type-check.yml` | PR y push a `main`, manual | Pyright estricto |
| `e2e.yml` | PR a `main`, manual | Playwright headless (`playwright install --with-deps chromium` en cada ejecución) |
| `postgresql.yml` | Manual | Servicio `postgres:16` + marcador `postgresql` |
| `benchmarks.yml` | Manual | Smoke de latencia, sin gate de regresión |

Lanzar a mano: `gh workflow run <fichero>.yml --ref main`.

## Huecos conocidos

- `utils/mail.py` y `utils/wxr.py` fuera de la cobertura medida.
- E2E solo cubre login, publicar entrada, contacto y portada.
- PostgreSQL y benchmarks no corren solos en CI; dependen de lanzarlos a mano.

---

*Testing analysis: 2026-12-06*
