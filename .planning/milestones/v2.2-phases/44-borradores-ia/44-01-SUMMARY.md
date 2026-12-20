---
phase: 44-borradores-ia
plan: 01
status: complete
completed: 2026-12-07
requirements: [GEN-01, GEN-04, GEN-05]
---

# 44-01 — Backend de borradores con IA

## Hecho

- **Datos (GEN-04):** `Post.ai_assistance` (`None` | `'generated'` | `'assisted'`, constantes `AI_GENERATED`/`AI_ASSISTED`) y migración `g44aiassist01` (revisa `f20baseline001`); `upgrade → downgrade → upgrade` probado en SQLite.
- **`utils/ai/drafts.py` (strict, sin Flask):** `parse_draft_form` (tema obligatorio ≤ 300, público ≤ 200, instrucciones ≤ 2000, tono y extensión de listas cerradas), `DRAFT_SYSTEM`, `build_draft_request` (`operation_name='draft'`), `split_draft` (título desde `# `, cuerpo vacío → `AIInvalidOutputError`) y `sse_event` (JSON en una línea `data:`).
- **Rutas (`views/admin.py`):**
  - `GET/POST /admin/post/ai` (`admin.post_ai`): formulario; el POST sin JS genera entero, guarda y redirige a la edición, o vuelve con flash y los valores enviados.
  - `POST /admin/post/ai/stream` (`admin.post_ai_stream`): SSE `chunk`/`done`/`error` con `X-Accel-Buffering: no` y `Cache-Control: no-cache`; 400 JSON si el formulario no es válido; 503 JSON si la IA está desactivada.
  - El generador común `_draft_events` guarda solo cuando el stream termina sin error. Rechazo, truncado, `AIError`, excepción (con `rollback` y `logger.exception`) o desconexión (`GeneratorExit`) → ninguna entrada.
  - La edición muestra "Borrador generado por IA: revísalo antes de publicar" mientras siga sin publicar (no flash: dentro de un stream no persistiría).
- **Límite (GEN-05):** `rate_limited` acepta `scope`, `key_func` y `max_calls` callable; las rutas de IA usan `scope='ai'` por id de administrador y `AI_RATE_LIMIT_PER_HOUR` (20 por defecto). `/contacto` mantiene su clave por IP. `MemoryRateLimitBackend` con `threading.Lock` (8 hilos × 50 → exactamente 100 permitidas).
- Plantilla `admin/post_ai.html` funcional y accesible sin JS; 44-02 añade el streaming en el navegador y el CSS.

## Verificación

- `pytest`: **322 passed** (17 de integración nuevos, 24 de `drafts`, 4 del limitador, 1 de migración). Pyright strict: 0 errores con el venv Linux.
- Gunicorn 21.2.0 `gthread --threads 4 --timeout 2` con la app real y un `FakeProvider` lento (1 s por fragmento): los eventos llegan uno por segundo, el stream de 4 s termina con `done` y no hay `WORKER TIMEOUT`.

## Desviaciones

- `FakeProvider` no se reexporta desde `utils.ai`; los tests lo importan de `utils.ai.fake` (como en la fase 43).
