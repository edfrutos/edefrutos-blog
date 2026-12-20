# Phase 44: Borradores con IA — Research

**Fecha:** 2026-12-07
**Requisitos:** GEN-01, GEN-04, GEN-05 (+ la parte de UI de AI-03: acciones desactivadas con explicación)
**Base:** capa `utils/ai/` de la fase 43 (`get_ai_provider()`, `TextStream`, `AIError.user_message`, `FakeProvider`). Humo real contra la API superado (2 passed, 2026-12-07).

## 1. Decisión cerrada: Gunicorn `gthread` + SSE

Elegida por el usuario (opción a del ROADMAP). Prueba local con Gunicorn 21.2.0 (la versión fijada) y un stream SSE de 8 s:

| Configuración | Eventos recibidos | `/ping` durante el stream | `WORKER TIMEOUT` |
|---|---|---|---|
| `sync --timeout 3` | 3/9 (cortado) | 2,4 s (bloqueado) | 2 |
| `sync --timeout 30` | 9/9 | 7,0 s (bloqueado) | 0 |
| `gthread --threads 4 --timeout 3` | 9/9 | 0,003 s | 0 |

- Con `sync`, el árbitro mata el worker al superar `--timeout` y, mientras genera, el worker no atiende nada más.
- Con `gthread`, `--timeout` vigila el latido del proceso, no la duración de la petición; la generación ocupa un hilo.
- **Trampa detectada:** `--worker-class sync` con `--threads > 1` pasa a `gthread` sin avisar. Hay que poner `--worker-class gthread` explícito.
- Config resultante: `--workers 2 --worker-class gthread --threads 4 --timeout 120`.
- Nginx: Flask envía `X-Accel-Buffering: no` (Nginx no almacena el stream) y `Cache-Control: no-cache`. `proxy_read_timeout` cuenta el silencio entre bytes; mientras el modelo razona aún no hay texto, así que se sube a 300 s en `DEPLOY.md`.
- `run_flask.sh` y `start.sh` ejecutan la imagen Docker, así que heredan el `CMD` del `Dockerfile`.

## 2. Diseño

### Flujo

1. `GET /admin/post/ai` → formulario: tema (obligatorio, ≤ 300), tono (select), extensión (select), público (≤ 200) e instrucciones adicionales (≤ 2000), con CSRF. Si la IA está desactivada: aviso con `AIDisabledError.user_message` y botón deshabilitado.
2. **Con JS:** `fetch` POST `FormData` (incluye `csrf_token`) a `/admin/post/ai/stream` → `text/event-stream`:
   - `event: chunk` `data: {"text": "..."}` (texto en vivo);
   - `event: done` `data: {"post_id": n, "edit_url": "..."}` → el navegador navega a la edición;
   - `event: error` `data: {"message": "..."}` → mensaje y nada guardado.
   `EventSource` solo admite GET, por eso se usa `fetch` + `ReadableStream` y un parser SSE mínimo.
3. **Sin JS (mejora progresiva):** el mismo formulario hace POST a `/admin/post/ai`; el servidor consume el stream entero, guarda y redirige a la edición (o vuelve al formulario con un flash de error).
4. Edición (`admin.post_edit`): aviso fijo "Borrador generado por IA: revísalo antes de publicar" mientras `ai_assistance == 'generated'` y no esté publicado. Sin flash, porque en un stream la cookie de sesión ya salió con las cabeceras y un `flash()` posterior se perdería.

### Guardado (criterio 2: sin entradas vacías)

Solo cuando la iteración termina sin error. `AIRefusalError`, `AITruncatedError`, cualquier otro `AIError`, una excepción inesperada o la desconexión del cliente (`GeneratorExit`) no guardan nada. Título: el prompt pide empezar por `# Título`. Se toma la primera línea `# ` como título (recortado a 200) y el resto como contenido. Sin encabezado, el título es el tema. Contenido vacío tras quitar el título → `AIInvalidOutputError`, no se guarda.

### Datos (GEN-04)

`Post.ai_assistance: str | None` (`String(20)`): `None` | `'generated'` (esta fase) | `'assisted'` (fase 45). Migración Alembic `add_column` nullable; el `downgrade` usa `batch_alter_table` (SQLite). Badge en el listado del admin. No se expone en la API pública.

### Seguridad (GEN-05)

- `@admin_required` en las tres rutas; CSRF de Flask-WTF (el campo `csrf_token` viaja en `FormData`).
- Límite por **usuario**: `rate_limited` se amplía con `scope` y `key_func` (clave `ai:<user_id>`, separada del límite por IP del contacto) y `max_calls` configurable en tiempo de petición (`AI_RATE_LIMIT_PER_HOUR`, 20 por defecto). Las rutas sin `scope` conservan la clave actual (solo la IP).
- `MemoryRateLimitBackend` no tiene lock. Con `gthread` hay varios hilos por proceso, así que se añade un `threading.Lock`.
- La vista previa usa `textContent`, nunca `innerHTML`: el Markdown del modelo no se interpreta en el navegador.

### Prompt (`utils/ai/drafts.py`, strict y sin Flask)

- `system`: editor de un blog técnico en español de España; responde solo con el artículo en Markdown, empezando por `# Título`, sin preámbulos ni cierres meta, sin inventar enlaces ni datos concretos que no se puedan verificar.
- `prompt`: tema + tono + extensión orientativa (corta ≈ 400, media ≈ 800, larga ≈ 1500 palabras) + público + instrucciones, en bloques etiquetados.
- `operation_name='draft'` (aparece en `ai.call`).

### Accesibilidad y diseño

- Plantilla `admin/post_ai.html` con `page_header`, clases de formulario existentes (`form-group`, `form-hint`, `btn`), sin estilos inline. JS externo `static/js/admin-ai-draft.js` con `defer` (patrón de `admin-export.js`). CSS en la sección Admin de `app.css` con tokens.
- Estado con `role="status"` (`aria-live="polite"`) para "Generando…" y "Guardado"; errores con `role="alert"`; vista previa `<pre>` con `aria-busy` mientras genera, sin anunciar cada fragmento. Botón "Cancelar" (`AbortController`): el servidor ve la desconexión y no guarda.
- El panel muestra "Nueva entrada con IA" junto a "Nuevo post"; si la IA está desactivada, un `<span>` con aspecto de botón deshabilitado y el motivo en `title` y en texto visible para lectores de pantalla.

## 3. Riesgos

| Riesgo | Mitigación |
|---|---|
| `flash()` dentro del stream no persiste | Aviso derivado del estado del post en la edición |
| Contexto de app y `current_user` dentro del generador | `stream_with_context`; `user_id` capturado antes de empezar el stream |
| Proxy que almacena el SSE | `X-Accel-Buffering: no`, `Cache-Control: no-cache`; `proxy_read_timeout 300s` documentado |
| Carreras en el limitador con hilos | Lock en el backend de memoria; Redis ya es atómico por pipeline |
| E2E con hilos y `FakeProvider` compartido | Un solo test encola su texto; servidor Werkzeug de un hilo en el E2E |
