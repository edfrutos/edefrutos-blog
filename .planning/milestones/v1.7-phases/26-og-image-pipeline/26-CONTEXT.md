# Phase 26: OG image pipeline — Context

**Gathered:** 2026-05-26
**Status:** Ready for planning (auto defaults)

<domain>
## Phase Boundary

Generar companion `.og.jpg` (1200×630) desde imagen destacada local y enlazarlo en `og:image` / `twitter:image`. Sin sitemap, sin re-procesado masivo histórico, sin editor visual OG.

</domain>

<decisions>
## Implementation Decisions

### Naming y ubicación
- **D-01:** Companion `{stem}.og.jpg` junto al JPEG en `UPLOAD_FOLDER` (p. ej. `uploads/{uuid}.jpg` → `uploads/{uuid}.og.jpg`).
- **D-02:** Solo uploads locales bajo `static/uploads/`; URLs externas (`http/https`) no generan companion (meta sigue usando URL externa).

### Pipeline Pillow
- **D-03:** Tamaño objetivo **1200×630** px (ratio Open Graph estándar).
- **D-04:** Estrategia **center crop cover** al ratio 1200:630, luego `LANCZOS` resize; documentado en docstring del generador.
- **D-05:** Calidad JPEG OG ~85, `optimize=True`; sin presupuesto 200KB de upload (asset social distinto).

### Cuándo generar
- **D-06:** En `upload_image` (EasyMDE): tras escribir `.jpg`, generar `.og.jpg` desde bytes JPEG optimizados (misma fuente).
- **D-07:** En `post_new` / `post_edit` tras `commit`: llamar `sync_post_og_image(post)` si `featured_image_url` resuelve a JPEG local en uploads.
- **D-08:** Sin backfill de posts/uploads históricos (política v1.5/v1.6).

### Meta tags (PERF-02b)
- **D-09:** `post_social_image_url` prioriza companion `.og.jpg` (URL absoluta) si existe en disco; si no, featured JPEG absoluta; si no hay featured, `DEFAULT_OG_IMAGE`.
- **D-10:** Helper `og_url_for_jpeg(relative_path)` — paridad con `webp_url_for_jpeg` (`uploads/*.jpg` only).

### Degradación
- **D-11:** Fallo generación/escritura OG → `logger.warning('og_write_failed', ...)`; no bloquea upload ni guardado de post.

### Tests
- **D-12:** Unitarios: dimensiones 1200×630, crop ratio, lookup URL companion.
- **D-13:** Integración: guardar post con imagen en markdown → GET `/post/{slug}` contiene `og:image` con `.og.jpg` absoluto.

</decisions>

<deferred>
## Deferred

- Re-generar OG para todos los posts existentes
- Campo manual `featured_image_url` en formulario admin (columna existe; UI no expuesta)
- `og:image:width` / `og:image:height` meta extras

</deferred>
