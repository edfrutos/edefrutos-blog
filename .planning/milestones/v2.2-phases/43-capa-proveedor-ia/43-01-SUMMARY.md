---
phase: 43-capa-proveedor-ia
plan: 01
status: complete
completed: 2026-12-07
requirements:
  - AI-01
  - AI-03
  - AI-04
  - AI-05 (formato del registro; uso desde AnthropicProvider en 43-02)
---

# 43-01 Summary — Contrato, configuración, FakeProvider y /health

## Entregado

- **`utils/ai/base.py`** — `TextRequest`, `StructuredRequest[T]`, `AIResult`, `StructuredResult[T]`, `TextStream` (iterable de un solo uso; `.result` tras agotarlo; al abandonarlo cierra en el acto el generador del proveedor), `AIProvider` (Protocol) y la jerarquía `AIError` con `code` y `user_message` en español: `AIDisabledError(reason)`, `AIConfigError`, `AIRateLimitError`, `AIUnavailableError`, `AIRequestError`, `AIRefusalError(category)`, `AITruncatedError`, `AIInvalidOutputError`.
- **`utils/ai/config.py`** — `AISettings` (clave con `repr=False`), `load_ai_settings(config, allow_fake=)` y `ai_status()`. Ningún valor erróneo lanza: desactiva la IA con `reason` (`disabled`, `missing_key`, `unknown_provider`, `invalid_effort`, `fake_not_allowed`) o vuelve al valor por defecto con aviso (números).
- **`utils/ai/call_log.py`** — `log_ai_call()`: evento structlog `ai.call` con operación, proveedor, modelo, effort, outcome, stop_reason, tokens, duración y ambos request ids. Su firma no admite contenido.
- **`utils/ai/fake.py`** — `FakeProvider` determinista: colas de texto/estructurado/errores, `calls`, rechazo y truncado al final del stream, `outcome='cancelled'` al abandonarlo.
- **`utils/ai/__init__.py`** — API pública (`__all__`), `NullProvider`, `init_ai(app, allow_fake=)`, `get_ai_provider()`, `get_ai_settings()`.
- **`config/config.py`** — variables `AI_*` y `ANTHROPIC_API_KEY`; `TestingConfig` con `AI_PROVIDER='none'` y sin clave.
- **`app.py`** — `init_ai()` tras `setup_logging()`; `fake` permitido solo con entorno development/testing declarado explícitamente (misma regla que la semilla del admin). `/health` añade `ai` sin alterar `status`.
- **`requirements.txt`** — `anthropic>=2.17,<3`, `pydantic>=2.7,<3`. **`pyrightconfig.json`** — `utils/ai` en strict. **`.env.example`** — bloque IA comentado.

## Desviaciones del plan

- El registro vive en `utils/ai/call_log.py` en lugar de `utils/ai/logging.py`, para no confundirlo con el módulo `logging` de la biblioteca estándar.
- Razones extra en `AIDisabledError`: `unknown_provider` (AI_PROVIDER con valor desconocido) además de las previstas.
- `AI_PROVIDER=anthropic` con clave queda, de forma transitoria, como `NullProvider('not_implemented')` (y `/health` → `configured: false`) hasta 43-02.

## Verificación

- `pytest -q`: **247 passed** (207 antes; +40 en `test_ai_base.py`, `test_ai_config.py`, `test_ai_fake.py` y `test_health.py`), sin red.
- `pyright` (proyecto completo, intérprete Linux): 0 errores; comprobado que detecta un error provocado en `utils/ai/`.
- `grep "anthropic" views/ models/ utils/ app.py`: sin imports del SDK.
- Entorno: venv Linux temporal con Python 3.14 (el `.venv` del repo es de macOS). CI usará su propia versión.
