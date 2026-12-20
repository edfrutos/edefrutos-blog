# Phase 45: Asistente en el editor — Research

**Fecha:** 2026-12-08
**Requisitos:** GEN-02, GEN-03 (+ la parte `'assisted'` de GEN-04)
**Base:** capa `utils/ai/` (fase 43) y patrón SSE + `rate_limited(scope='ai')` de la fase 44.

## 1. Decisiones

| Tema | Decisión | Motivo |
|---|---|---|
| Transporte de reescribir/resumir/corregir | SSE (`fetch` + `ReadableStream`), como 44 | Reescribir el texto completo puede tardar; se reutiliza el parser y el endpoint no guarda nada |
| Transporte de metadatos | JSON (`generate_structured`) | Respuesta corta y estructurada; validación Pydantic + normalización propia |
| "Meta description" | Campo `summary` del formulario | `post_meta_description()` ya usa `summary` (truncado a 160) para `og:description` |
| Regla de los 160 | `truncate_meta_description()` de `utils/seo_helpers.py` | Requisito: misma regla. Importarlo arrastra Flask a `utils/ai/assist.py`; se acepta |
| Etiquetas | Lista → normalizada (minúsculas, sin comas, ≤ 40 car., sin duplicados, máx. 6) → CSV | El formulario guarda etiquetas separadas por comas |
| Ámbito | Selección si la hay; si no, el texto completo | Se muestra en el panel antes de pedir |
| Aplicar una propuesta | `cm.replaceRange()` sobre el rango guardado al pedir, solo si ese rango sigue teniendo el texto original | Si el autor editó mientras tanto, no se pisa nada: se avisa y se puede copiar la propuesta. `replaceRange` se deshace con Ctrl+Z |
| Descartar | Oculta la propuesta; no toca editor ni campos | Criterio 1 |
| `ai_assistance='assisted'` | Campo oculto `ai_assisted=1` que el JS pone al aceptar; `post_new`/`post_edit` lo aplican solo si el valor actual es `None` | Un borrador `'generated'` sigue siéndolo |
| Sin JS | El asistente no aparece (EasyMDE ya exige JS); panel con `hidden` que el JS muestra | Mejora progresiva coherente |
| Acceso al editor | `window.postEditor = easyMDE` en el script existente de `post_form.html` | El JS nuevo es externo (`admin-ai-assist.js`, `defer`) |

## 2. Endpoints

- `POST /admin/post/ai/assist` → `text/event-stream`: `chunk {text}`, `done {text}` (texto final limpio: sin preámbulo de vallas ```` ```markdown ```` que envuelvan todo), `error {message}`. 400 JSON `{errors}` si el formulario no es válido; 503 JSON si la IA está desactivada.
  - Formulario: `action` ∈ `rewrite|summarize|correct`, `text` (1–20 000 caracteres).
- `POST /admin/post/ai/metadata` → JSON `{title, meta_description, tags}`; 400 `{errors}`, 503 `{error}` (desactivada), 502 `{error}` (cualquier `AIError` del proveedor: mensaje `user_message`).
  - Formulario: `title` (opcional, ≤ 200), `content` (obligatorio, ≤ 50 000; se envían al modelo los primeros 20 000).
- Ambos: `@admin_required`, `@rate_limited(_ai_rate_limit, scope='ai', key_func=_ai_user_key)`, CSRF (el `csrf_token` viaja en `FormData`).

## 3. Prompts (`utils/ai/assist.py`, strict)

- Sistema común: editor de un blog técnico en español de España; recibe un fragmento en Markdown; responde **solo** con el texto resultante en Markdown, sin preámbulos, comentarios ni vallas de código alrededor; conserva enlaces, imágenes (`![...](...){.clase}`), bloques de código y el idioma; no inventa datos.
- `rewrite`: misma información, más clara y fluida, extensión similar.
- `summarize`: resumen fiel de ≈ 1/4 de la extensión, sin información nueva.
- `correct`: solo ortografía, gramática y puntuación; no cambia estilo ni contenido; si no hay nada que corregir, devuelve el texto igual.
- Metadatos: título ≤ 70 car. (atractivo, sin clickbait), meta description de 120–155 car. en una frase sin comillas, 3–6 etiquetas cortas en minúsculas. Salida `PostMetadata(title: str, meta_description: str, tags: list[str])`.

## 4. Accesibilidad y diseño

- Panel "Asistente de IA" como `.post-form__section.card` bajo el editor; botones nativos (`<button type="button">`), `aria-describedby` con el ámbito ("Se aplicará a la selección / a todo el texto").
- Estado `role="status"`, errores `role="alert"`; propuesta en `<pre>` con `aria-busy` durante la generación y `tabindex="0"`; al terminar, el foco pasa al botón "Aceptar" (anunciado por el estado).
- Metadatos: lista `<dl>` con cada sugerencia y su botón "Usar"; "Usar todas" y "Descartar".
- IA desactivada: el panel se muestra con el motivo y los botones `disabled` (mismo criterio que el panel del admin).
- Sin estilos inline; CSS en la sección Admin de `app.css` con tokens (`ai-assist__*`), reutilizando `.ai-draft__preview` para la propuesta.

## 5. Riesgos

| Riesgo | Mitigación |
|---|---|
| El autor edita mientras llega la propuesta | Se comprueba el rango antes de aplicar; si cambió, aviso y no se aplica |
| El modelo envuelve la respuesta en ```` ``` ```` o añade "Aquí tienes…" | El prompt lo prohíbe; `clean_assist_output` quita una valla que envuelva todo el texto |
| Texto enorme | Límite de 20 000 caracteres (400 con mensaje claro) |
| Etiquetas con comas o duplicadas | Normalización en servidor |
| Meta description > 160 | `truncate_meta_description()` en servidor |
