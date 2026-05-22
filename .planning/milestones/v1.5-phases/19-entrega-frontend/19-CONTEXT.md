# Phase 19: Entrega frontend - Context

**Gathered:** 2026-05-21
**Status:** Ready for planning

<domain>
## Phase Boundary

Navegadores compatibles cargan WebP en el frontend público; el resto recibe JPEG sin URLs rotas. Entrega vía macro Jinja `<picture>` reutilizable en **listado de blog** (`blog.html`, imágenes destacadas) y **contenido Markdown renderizado** (`post_detail.html` vía filter). Consume `webp_url_for_jpeg` de fase 18.

Fuera de alcance: avatars (`uploads/avatars/`), vistas admin (preview/dashboard), index u otras páginas, re-proceso batch histórico, AVIF/CDN, cambio de URLs almacenadas en Markdown.

</domain>

<decisions>
## Implementation Decisions

### Imágenes en contenido Markdown
- **D-01:** Integrar conversión `<picture>` en **post-proceso HTML** dentro de `rewrite_markdown_image_urls` (mismo pipeline que ya valida existencia y reescribe `src`).
- **D-02:** URLs externas (`http://`, `https://`, `data:`) → `<img>` sin cambios; no intentar WebP.
- **D-03:** Solo rutas locales `uploads/*.jpg` con companion WebP en disco → emitir `<picture>`; avatars, PNG, otros paths → `<img>` JPEG.
- **D-04:** Mantener política actual: fichero ausente en disco → **eliminar** `<img>` del HTML (evita 404).
- **D-05:** Preservar atributos del `<img>` original (`alt`, `class` de attr_list como `{.center}`, etc.) en el `<img>` fallback dentro de `<picture>`.

### Imágenes destacadas en listado (`blog.html`)
- **D-06:** Macro Jinja reutilizable (ej. `responsive_image` en partial/macros) invocada desde `blog.html`.
- **D-07:** Mantener `loading="lazy"`, `width="400"`, `height="300"` en el `<img>` fallback (paridad UI-SPEC fase 2).
- **D-08:** `featured_image_url` externa (http/https) → `<img>` simple, sin `<picture>`.
- **D-09:** Clase CSS `post-featured-image` en el `<img>` fallback; `<picture>` como contenedor sin clase de layout.

### Alcance de templates
- **D-10:** Superficies objetivo: `blog.html` (featured) + contenido Markdown en `post_detail.html` (filter `markdown`).
- **D-11:** Admin (post_form preview, dashboard) **fuera de alcance**.
- **D-12:** Avatars referenciados en Markdown **fuera de alcance** (sin companion WebP).

### Degradación sin companion WebP
- **D-13:** Sin companion (uploads históricos, fallo parcial WebP, PNG) → **`<img>` JPEG simple**, idéntico al markup actual (sin wrapper `<picture>`).
- **D-14:** Con companion → markup estándar:
  ```html
  <picture>
    <source type="image/webp" srcset="{webp_url}">
    <img src="{jpeg_url}" alt="..." ...>
  </picture>
  ```

### Claude's Discretion
- Ubicación exacta del archivo macro (`templates/macros/images.html` vs `templates/_macros.html`).
- Factorización interna en `rewrite_markdown_image_urls` (función auxiliar `_img_to_picture` vs inline).
- Cómo derivar path relativo `uploads/*.jpg` desde URL resuelta `/static/uploads/{id}.jpg` para llamar `webp_url_for_jpeg`.
- Cobertura pytest: post-proceso HTML + partial Jinja; extensión smoke E2E si aplica.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Roadmap y requisitos
- `.planning/ROADMAP.md` — Goal fase 19, success criteria, dependencia fase 18
- `.planning/REQUIREMENTS.md` — PERF-01c (`<picture>`), PERF-01d (helper companion)
- `.planning/PROJECT.md` — JPEG fallback obligatorio, Pillow-only, sin batch histórico

### Fase 18 (upstream)
- `.planning/phases/18-upload-dual-format/18-CONTEXT.md` — Decisiones upload y helper
- `.planning/phases/18-upload-dual-format/18-01-SUMMARY.md` — Entregables verificados
- `utils/image_helpers.py` — `webp_url_for_jpeg(relative_path)` API

### UI y listado existente
- `.planning/milestones/v1.0-phases/02-ux-features/02-UI-SPEC.md` — Layout post-card 40/60, lazy loading, placeholder
- `.planning/milestones/v1.0-phases/02-ux-features/02-03-SUMMARY.md` — Implementación blog.html + CSS

### Código de referencia
- `templates/blog.html` — Featured image actual (`<img class="post-featured-image">`)
- `templates/post_detail.html` — `{{ post.content | markdown | safe }}`
- `app.py` — Filter `markdown` + pipeline `rewrite_markdown_image_urls`
- `utils/markdown_helpers.py` — `rewrite_markdown_image_urls`, `resolve_public_media_url`
- `models/post.py` — `featured_image_url` property

### Research
- `.planning/research/FEATURES.md` — Contexto WebP/LCP y lazy loading

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `webp_url_for_jpeg('uploads/{id}.jpg')` — Resuelve URL WebP si companion existe; `None` si no.
- `rewrite_markdown_image_urls(html)` — Regex `_IMG_SRC_RE` reemplaza `<img src="...">`; punto natural para emitir `<picture>`.
- `resolve_public_media_url(url)` — Normaliza rutas a `/static/...` con check existencia-on-disk.
- `post.featured_image_url` — URL efectiva (manual o primera imagen Markdown) ya resuelta.

### Established Patterns
- Markdown pipeline: `md_lib.markdown()` → `rewrite_markdown_image_urls()` → `Markup`.
- Listado: `<img loading="lazy" width="400" height="300" class="post-featured-image">`.
- Imágenes sin fichero: omitidas del HTML (no 404).
- CSS layout en `base.html` apunta a `.post-featured-image` en el elemento visible.

### Integration Points
- **Macro Jinja** — Invocada desde `blog.html` con `jpeg_url`, `alt`, clases; internamente llama lógica equivalente a `webp_url_for_jpeg`.
- **Post-proceso Markdown** — Tras resolver `src` a URL pública, derivar path relativo y consultar companion antes de emitir markup.
- **Pytest** — Extender `tests/unit/utils/test_markdown_helpers.py`; posible render Jinja con app context.

</code_context>

<specifics>
## Specific Ideas

- Degradación progresiva: uploads nuevos obtienen WebP; históricos siguen con `<img>` JPEG sin cambio visible.
- Preservar accesibilidad: `alt` y clases Markdown (`{.center}`) intactos tras conversión.
- Sin markup `<picture>` vacío o redundante cuando no hay source WebP.

</specifics>

<deferred>
## Deferred Ideas

- Admin preview con `<picture>` — fuera de alcance D-11.
- Avatars dual-format en contenido — fase propia o backlog (fase 18 deferred).
- Primera card listado con `loading="eager"` para LCP — UI-SPEC lo mencionó; usuario eligió mantener lazy en todas (D-07).
- Index.html u otras páginas con imágenes de posts — no incluidas (D-10).

</deferred>

---

*Phase: 19-entrega-frontend*
*Context gathered: 2026-05-21*
