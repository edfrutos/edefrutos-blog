# Phase 43: Capa de proveedor IA — Research

**Fecha:** 2026-12-07
**Requisitos:** AI-01, AI-02, AI-03, AI-04, AI-05
**Fuentes:** skill `claude-api` (docs Python del SDK, 2026-11), SDK `anthropic` 2.17.0 instalado en un venv temporal y ejercitado con `httpx2.MockTransport` (sin red).

## 1. Hallazgos verificados

### 1.1 Versión del SDK — corrige la nota del ROADMAP

La nota técnica del ROADMAP dice "serie 1.x". En PyPI la versión actual es **`anthropic` 2.17.0** (2.0.0 es la primera que envía la versión de API `2026-10-21` por defecto). Para código nuevo se usa 2.x:

- `Requires-Python >=3.10` → compatible con `python:3.11-alpine` y con el CI.
- Dependencias: `httpx2`, `pydantic` 2, `jiter`, `anyio`, `opentelemetry-api`… (no `httpx`). `pydantic-core` y `jiter` publican wheels musllinux; el `Dockerfile` ya instala `gcc musl-dev` por si acaso.
- Versión de API `2026-10-21`: rechaza `temperature`/`top_p`/`top_k` en Messages → **no enviarlos nunca**.
- Pin: `anthropic>=2.17,<3` (versión mayor fijada, como pide la nota).

### 1.2 Superficie del SDK comprobada (2.17.0)

| Necesidad | API real comprobada |
|---|---|
| Texto largo en streaming | `client.beta.messages.stream(...)` → context manager; `stream.text_stream` (iterador de `str`), `stream.get_final_message()`, **`stream.request_id`** (el mensaje final no lleva `_request_id`) |
| Salida estructurada | ~~`client.beta.messages.parse(...)`~~ — **descartado en 43-02** (ver §1.5). Se usa `client.beta.messages.create(..., output_config={'effort': ..., 'format': {'type': 'json_schema', 'schema': anthropic.transform_schema(Modelo)}})` + `Modelo.model_validate_json(texto)` tras comprobar `stop_reason`; `._request_id` |
| Effort | `output_config={"effort": "medium"}`; `effort` y `format` conviven en el mismo `output_config` (verificado en el cuerpo enviado) |
| Fallback de servidor | `betas=["server-side-fallback-2026-07-01"]`, `fallbacks="default"` — solo existen en `client.beta.messages.*` (no en `client.messages.*`) |
| Rechazos | `message.stop_reason == "refusal"`; `message.stop_details` (`BetaRefusalStopDetails`: `category`, `explanation`) solo poblado en ese caso |
| `stop_reason` posibles | `end_turn`, `max_tokens`, `stop_sequence`, `tool_use`, `pause_turn`, `compaction`, `refusal`, `model_context_window_exceeded` |
| Uso | `message.usage.input_tokens`, `message.usage.output_tokens` |
| Cliente | `anthropic.Anthropic(api_key=..., timeout=..., max_retries=..., http_client=...)`; `timeout` en **segundos**; `max_retries` por defecto 2 (el SDK ya reintenta: no escribir bucles propios) |
| Errores tipados | `AuthenticationError`, `PermissionDeniedError`, `NotFoundError`, `RateLimitError`, `BadRequestError`, `OverloadedError`, `InternalServerError`, `APIStatusError`, `APITimeoutError`, `APIConnectionError` (base `AnthropicError`) |
| Tests sin red | `anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(handler))` permite devolver SSE o JSON grabados y leer los cabezales/cuerpo enviados |

Cuerpo real enviado en la prueba (stream): `{'model': 'claude-opus-5-5', 'max_tokens': 64000, 'output_config': {'effort': 'medium'}, 'fallbacks': 'default', 'stream': True}` con cabeceras `anthropic-beta: server-side-fallback-2026-07-01` y `anthropic-version: 2026-10-21`.

### 1.3 Modelo `claude-opus-5-5`

- Razonamiento siempre activo: **no enviar `thinking`** (omitirlo = adaptativo; `disabled` o `budget_tokens` → 400).
- `effort` por defecto `medium` en este modelo: se envía siempre explícito desde `AI_EFFORT`.
- Sin *prefill* (400). Sin `tool_choice` forzado (no lo necesitamos).
- `max_tokens`: 64000 en streaming, 16000 en la salida estructurada (valores por defecto recomendados; configurables).

### 1.5 `parse()` valida dentro de la llamada (hallazgo en 43-02)

Probado con `MockTransport`: `client.beta.messages.parse()` valida el JSON **antes de devolver**. Ante un rechazo (`stop_reason: "refusal"`, texto que no es JSON), un JSON incompleto (`max_tokens`) o un JSON que no cumple el modelo, la llamada lanza `pydantic.ValidationError` y el `stop_reason` se pierde. Eso impide cumplir AI-02 ("`stop_reason` comprobado antes de usar el contenido") y distinguir rechazo / truncado / salida inválida. Solución: `create()` con el esquema de `anthropic.transform_schema()` (idéntico al que envía `parse()`) y validación propia después de `_check_stop()`.

### 1.4 Semántica de rechazos con fallback

Con `fallbacks="default"` el servidor relanza la petición en otro modelo dentro de la misma llamada. Un `stop_reason == "refusal"` en el mensaje **final** significa que toda la cadena rechazó. En streaming, puede haberse emitido texto parcial antes del rechazo: el consumidor (fase 44) debe descartar el texto acumulado si la operación termina en `AIRefusalError`. Se documenta en la interfaz.

## 2. Decisiones de diseño (sin discuss-phase; tomadas de ROADMAP + REQUIREMENTS)

1. **Paquete** `utils/ai/` en Pyright strict: `base.py` (contrato, tipos y errores), `config.py` (lectura de config + estado), `fake.py`, `anthropic_provider.py`, `__init__.py` (fábrica `init_ai(app)` / `get_ai_provider()`).
2. **Contrato síncrono** (Gunicorn sync/gthread, sin asyncio):
   - `stream_text(request: TextRequest) -> TextStream` — `TextStream` es iterable de fragmentos `str`; tras agotarse expone `.result: AIResult` (stop_reason, modelo, tokens, request ids). Errores de rechazo/truncado se lanzan al terminar la iteración.
   - `generate_structured(request: StructuredRequest[T]) -> StructuredResult[T]` con `T` ligado a `pydantic.BaseModel`.
   - Las vistas solo importan de `utils.ai` (contrato + `get_ai_provider()`), nunca `anthropic`.
3. **Errores propios** con `user_message` en español para el admin: `AIError` → `AIDisabledError`, `AIConfigError` (auth/permiso/modelo inexistente), `AIRateLimitError`, `AIUnavailableError` (timeout, conexión, 5xx, overloaded), `AIRequestError` (400), `AIRefusalError` (con `category`), `AITruncatedError` (`max_tokens`/ventana de contexto), `AIInvalidOutputError` (salida estructurada no validable). Traducción del SDK de más específico a más general.
4. **Configuración por entorno** (en `Config`): `AI_PROVIDER` (`anthropic` | `none` | `fake`; por defecto `anthropic`), `AI_MODEL` (`claude-opus-5-5`), `AI_EFFORT` (`medium`; valida `low|medium|high|xhigh|max`), `ANTHROPIC_API_KEY`, `AI_TIMEOUT` (segundos, 120), `AI_MAX_RETRIES` (2), `AI_FALLBACKS` (`true`), `AI_MAX_TOKENS_TEXT` (64000), `AI_MAX_TOKENS_STRUCTURED` (16000). `TestingConfig`: `AI_PROVIDER='none'` y sin clave.
   - `fake` solo se acepta con `TESTING` o `FLASK_ENV` `development`/`testing` (lo usará el E2E de la fase 44); en producción se ignora con aviso y queda desactivado.
   - Sin clave o `none` → `NullProvider` que lanza `AIDisabledError` con la razón; la app arranca igual.
5. **`/health`** añade `ai: {configured, provider, model, reason?}`; la IA es opcional, así que **no** cambia el `status` global. Nunca incluye la clave.
6. **Registro (AI-05)**: logger structlog `ai`, evento `ai.call` con `operation`, `provider`, `model`, `effort`, `outcome` (`ok`/tipo de error), `stop_reason`, `input_tokens`, `output_tokens`, `duration_ms`, `provider_request_id`, `request_id` (`utils.logging_config.get_request_id()`). Nunca prompt, salida ni clave. Lo emite un helper común usado por ambos proveedores reales (y el fake, para testear el formato).
7. **Tests**: suite con `FakeProvider` determinista (respuestas programables, registro de llamadas, errores inyectables). `AnthropicProvider` se prueba con `httpx2.MockTransport` (cuerpos y SSE grabados): cero red, cero coste. Humo real tras marcador opt-in `anthropic_live` (excluido en `addopts`, como `postgresql`), y además `skip` sin `ANTHROPIC_API_KEY`.

## 3. Riesgos

| Riesgo | Mitigación |
|---|---|
| Pyright strict con tipos del SDK (`Unknown` en beta params) | Construir kwargs con los `TypedDict` del SDK o tiparlos explícitamente; `cast` localizado y comentado si hiciera falta |
| `import anthropic` añade tiempo de arranque | Import perezoso dentro de `AnthropicProvider`/`init_ai` solo cuando `AI_PROVIDER=anthropic` con clave |
| El `.venv` del proyecto es de macOS | Verificación en CI (`tests.yml`, `type-check.yml`) y/o venv Linux temporal |
| Coste accidental en CI | Ningún test instancia el cliente real sin `MockTransport`; el humo requiere `-m anthropic_live` **y** clave |
| Texto parcial antes de un rechazo | Documentado en `TextStream`; la fase 44 descarta y no guarda |
