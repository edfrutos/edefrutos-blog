# Phase 30: BlogPosting JSON-LD - Context

**Gathered:** 2026-05-27
**Status:** Ready for planning

<domain>
## Phase Boundary

Añadir `<script type="application/ld+json">` con schema `BlogPosting` en el detalle de cada post **publicado** (`/post/<slug>`). Reutiliza helpers SEO existentes. Sin JSON-LD en admin/auth, borradores ni listado (fase 31).

</domain>

<decisions>
## Implementation Decisions

### Author
- **D-01:** `author` = objeto `Person` con solo `name` = `post.author.full_name` (fallback `'Autor'` si no hay relación).
- **D-02:** No incluir `url`, `email` ni `alternateName` — no existe perfil público de autor.

### Schema fields
- **D-03:** Alcance **mínimo SEO-07** únicamente:
  - `@context`: `https://schema.org`
  - `@type`: `BlogPosting`
  - `headline`: `post.title`
  - `description`: vía `post_meta_description(post)`
  - `url`: canonical del post (`absolute_url(url_for('main.post_detail', slug=post.slug))`)
  - `image`: vía `post_social_image_url(post)` (URL absoluta)
  - `datePublished`: ISO 8601 desde `post.published_at`
  - `dateModified`: ISO 8601 desde `post.updated_at`
  - `author`: Person con `name` (D-01)
- **D-04:** Sin `publisher`, `keywords`, `mainEntityOfPage`, `articleBody`, `inLanguage` en esta fase.

### Generation
- **D-05:** Nuevo helper en `utils/seo_helpers.py` (p. ej. `post_blogposting_json_ld(post) -> dict[str, Any]`) que construye el dict del schema.
- **D-06:** Exponer helper como template global en `app.py` (paridad con `post_meta_description`, `post_social_image_url`).
- **D-07:** En `post_detail.html`, bloque `<script type="application/ld+json">` con `{{ post_blogposting_json_ld(post) | tojson }}` (o equivalente seguro).

### OG ↔ JSON-LD consistency
- **D-08:** El helper JSON-LD **debe** llamar a los mismos helpers que OG: `post_meta_description()`, `post_social_image_url()`, misma URL canonical — no duplicar lógica de truncado/imagen.
- **D-09:** Tests verifican JSON parseable en HTML y presencia de campos clave; no hace falta test de paridad explícita OG vs JSON-LD si reutilizan el mismo helper.

### Dates
- **D-10:** Fechas en ISO 8601 con timezone (UTC) — coherente con `datetime` timezone-aware del modelo.

### Tests
- **D-11:** Tests unitarios del helper en `tests/unit/utils/test_seo_helpers.py` (o archivo dedicado si crece).
- **D-12:** Test HTTP en ruta post publicado: presencia de `application/ld+json`, `@type":"BlogPosting"`, campos clave parseables.

### Claude's Discretion
- Nombre exacto del helper y serialización segura en template (`tojson` vs `json.dumps` en helper).
- Fallback de `datePublished` si `published_at` es None (post publicado debería tenerlo; usar `created_at` solo si necesario).
- Ubicación del `<script>` dentro de `{% block meta %}` o bloque adyacente en `<head>`.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Requirements & roadmap
- `.planning/REQUIREMENTS.md` — SEO-07 acceptance criteria
- `.planning/ROADMAP.md` — Phase 30 success criteria

### Prior phase context
- `.planning/milestones/v1.8-phases/29-listing-meta-tags/29-CONTEXT.md` — sin JSON-LD en listado (fase 31)
- `.planning/milestones/v1.8-phases/28-robots-canonical/28-CONTEXT.md` — canonical en post detail

### Existing implementation
- `utils/seo_helpers.py` — `post_meta_description`, `post_social_image_url`, truncado
- `utils/url_helpers.py` — `absolute_url()`
- `templates/post_detail.html` — OG/Twitter meta + canonical
- `templates/base.html` — `{% block meta %}`
- `models/post.py` — `published_at`, `updated_at`, `author`
- `models/user.py` — `full_name` property
- `tests/unit/views/test_robots_canonical.py` — patrón test HTTP HTML

### External
- [Google Search Central — BlogPosting structured data](https://developers.google.com/search/docs/appearance/structured-data/article) — referencia de campos recomendados (implementamos subconjunto mínimo acordado)

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `post_meta_description(post)` — misma description para OG y JSON-LD
- `post_social_image_url(post)` — companion OG JPEG o default
- `absolute_url()` — URLs absolutas con `SITE_URL`
- Template globals ya registrados en `app.py`

### Established Patterns
- Helpers SEO en `utils/seo_helpers.py`, expuestos como Jinja globals
- Meta social en `{% block meta %}` de `post_detail.html`
- Tests HTTP con `test_client` + asserts sobre substring HTML

### Integration Points
- `post_detail.html` — añadir script JSON-LD junto a meta OG existentes
- `app.py` — registrar nuevo global del helper
- Solo posts con `is_published=True` en ruta pública (ya filtrado en view)

</code_context>

<specifics>
## Specific Ideas

- Mantener paridad simple: si OG muestra X, JSON-LD muestra X vía el mismo helper.
- Autor como persona real (full_name), no Organization del sitio.

</specifics>

<deferred>
## Deferred Ideas

- `publisher` Organization / WebSite en BlogPosting — fuera del mínimo acordado; evaluar en fase futura si Google lo pide
- `keywords` desde tags del post — SEO-09 / extendido
- `BreadcrumbList` — SEO-09 backlog
- Página pública de autor con `@id` en Person — no existe; requiere fase propia
- JSON-LD WebSite en `/blog` — Phase 31 (SEO-07b)

</deferred>

---

*Phase: 30-blogposting-json-ld*
*Context gathered: 2026-05-27*
