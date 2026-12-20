---
phase: 43-capa-proveedor-ia
plan: 02
status: complete
completed: 2026-12-07
requirements:
  - AI-02
  - AI-05
---

# 43-02 Summary — AnthropicProvider, registro y humo opt-in

## Entregado

- **`utils/ai/anthropic_provider.py`** — `AnthropicProvider` sobre `anthropic` 2.x:
  - Texto: `client.beta.messages.stream()`; `stream.request_id`, tokens y `stop_reason` del mensaje final.
  - Estructurado: `client.beta.messages.create()` con `output_config.format` = `anthropic.transform_schema(Modelo)` y `Modelo.model_validate_json()` **después** de comprobar `stop_reason`.
  - Siempre `model`, `max_tokens` y `output_config.effort` explícitos; `betas=['server-side-fallback-2026-07-01']` + `fallbacks='default'` salvo `AI_FALLBACKS=false`. Nunca `thinking`, `temperature`, `top_p`, `top_k` ni *prefill*.
  - `refusal` → `AIRefusalError(category)`; `max_tokens`/`model_context_window_exceeded` → `AITruncatedError`; JSON no válido → `AIInvalidOutputError`.
  - `_translate()`: auth/permiso/404 → `AIConfigError`; 429 → `AIRateLimitError`; 400 → `AIRequestError`; timeout → `AIUnavailableError` (antes que conexión, de la que hereda); conexión → `AIUnavailableError`; resto ≥ 500 (incl. 529) → `AIUnavailableError`; resto < 500 → `AIRequestError`. Siempre `raise ... from exc`.
  - `ai.call` en `finally` para éxito, error y abandono (`outcome='cancelled'`), con `provider_request_id` también en errores HTTP.
- **`utils/ai/__init__.py`** — `init_ai` registra `AnthropicProvider` (import perezoso) con `AI_PROVIDER=anthropic` + clave; desaparece el estado transitorio `not_implemented`.
- **`utils/ai/call_log.py`, `utils/ai/config.py`** — logger obtenido en cada llamada (ver desviaciones).
- **Tests** — `tests/unit/utils/test_ai_anthropic_provider.py` (28 casos con `httpx2.MockTransport`: SSE y JSON grabados, cuerpo y cabeceras enviados, errores HTTP/red, registro); `tests/integration/test_ai_anthropic_live.py` (2 casos, marcador `anthropic_live` + skip sin clave).
- **`pytest.ini`** — marcador `anthropic_live`, excluido en `addopts`. Ningún workflow lo ejecuta.
- **Docs** — `DEPLOY.md` (§6, variables IA y diagnóstico vía `/health`), `.planning/codebase/TESTING.md` (comandos, inventario y patrón de tests de IA).

## Desviaciones del plan

1. **Sin `messages.parse()`** (el plan y AI-02 lo citaban). Probado: `parse()` valida dentro de la llamada y ante un rechazo o un JSON truncado lanza `pydantic.ValidationError` sin `stop_reason`, lo que hace imposible "comprobar `stop_reason` antes de usar el contenido". Se usa `create()` con el mismo esquema (`transform_schema`, idéntico al de `parse()`). Actualizados 43-RESEARCH §1.5, ROADMAP y el texto de AI-02.
2. **Logger sin caché de módulo**: con `cache_logger_on_first_use=True`, un proxy `structlog.get_logger('ai')` a nivel de módulo quedaba fijado a la primera configuración; en la suite completa, `capture_logs()` dejaba de ver eventos según el orden de los tests. Ahora se obtiene en cada llamada.
3. **TESTING.md** está en `.planning/codebase/TESTING.md`, no en la raíz.

## Verificación

- `pytest -q`: **275 passed, 13 deselected** (247 tras 43-01; +28 del proveedor). Sin red: ningún test construye un cliente sin `MockTransport` salvo el humo `anthropic_live`.
- `pytest -m anthropic_live` sin clave: 2 skipped.
- Prueba de mutación: con la comprobación de `refusal` desactivada fallan exactamente los 3 tests de rechazo.
- `pyright` (proyecto completo) con una copia temporal de `pyrightconfig.json` apuntando a un venv Linux con `anthropic` instalado: **0 errores**; un error provocado sobre `anthropic.Anthropic` se detecta, así que el SDK se resuelve de verdad. *Nota:* con la configuración del repo tal cual, Pyright en este sandbox usaba el `.venv` de macOS montado, que no tiene `anthropic`.
- Docker (`python:3.11-alpine`): ver `43-VERIFICATION.md`.
