# Phase 30: BlogPosting JSON-LD - Context

**Gathered:** 2026-05-28
**Status:** Ready for planning (auto defaults)

<domain>
## Phase Boundary

Emitir JSON-LD `BlogPosting` en el detalle de post publicado (`post_detail.html`), reutilizando helpers SEO existentes (`post_meta_description`, `post_social_image_url`, `absolute_url`). Sin JSON-LD en admin/auth, sin `WebSite` (fase 31), sin BreadcrumbList.

</domain>

<decisions>
## Implementation Decisions

### Ubicación y forma del JSON-LD
- **D-01:** Helper Python `post_blogposting_json_ld(post: Post) -> dict` en `utils/seo_helpers.py` — misma capa que meta OG/Twitter; testeable sin parsear Jinja.
- **D-02:** Template global en `app.py` (patrón `post_social_image_url`).
- **D-03:** Nuevo bloque `{% block structured_data %}{% endblock %}` en `base.html` dentro de `<head>`, después de `{% block meta %}`.
- **D-04:** `post_detail.html` rellena el bloque con `<script type="application/ld+json">{{ post_blogposting_json_ld(post) | tojson }}</script>`.

### Campos Schema.org BlogPosting
- **D-05:** `@context` = `https://schema.org`, `@type` = `BlogPosting`.
- **D-06:** `headline` = `post.title`; `description` = `post_meta_description(post)` (paridad con OG).
- **D-07:** `url` e `mainEntityOfPage` (@type WebPage, @id) = canonical absoluta del post (`absolute_url(url_for('main.post_detail', slug=post.slug))`).
- **D-08:** `image` = URL absoluta de `post_social_image_url(post)` (string, no array — una imagen suficiente).
- **D-09:** `datePublished` = ISO 8601 de `post.published_at` (timezone-aware); `dateModified` = ISO 8601 de `post.updated_at`.
- **D-10:** `author` = objeto `Person` con `name` = `post.author.full_name` si hay autor; fallback `"Autor"`.
- **D-11:** `inLanguage` = `"es-ES"` (alineado con `<html lang="es">`).

### Alcance y exclusiones
- **D-12:** Solo posts publicados en ruta pública — la view ya filtra; no JSON-LD en borradores.
- **D-13:** Sin `publisher` Organization en esta fase (defer SEO-09 / fase futura si hace falta rich results).
- **D-14:** Sin `@graph` ni múltiples entidades — un solo objeto BlogPosting (WebSite queda en fase 31).

### Tests
- **D-15:** Unit tests en `tests/unit/utils/test_seo_helpers.py` — dict con campos clave y URLs absolutas.
- **D-16:** Integration test en `tests/unit/views/test_post_meta.py` (o archivo hermano) — GET post publicado incluye `application/ld+json`, JSON parseable, `@type` BlogPosting, headline/description/url/image/dates/author.

### Claude's Discretion
- Formato exacto de fechas ISO (Z vs offset) — preferir UTC con sufijo `Z` si datetimes son UTC-aware.
- Orden de claves en el dict (sin impacto funcional).

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### SEO foundation (v1.7–v1.8)
- `.planning/milestones/v1.7-phases/24-site-url-foundation/24-CONTEXT.md` — `SITE_URL`, `absolute_url()`
- `.planning/milestones/v1.7-phases/25-social-meta-tags/25-01-SUMMARY.md` — meta OG en post detail
- `.planning/milestones/v1.8-phases/29-listing-meta-tags/29-CONTEXT.md` — helpers sitio (sin JSON-LD aún)

### Requirements
- `.planning/REQUIREMENTS.md` — SEO-07

### Implementation anchors
- `utils/seo_helpers.py` — helpers meta existentes
- `utils/url_helpers.py` — `absolute_url()`
- `templates/post_detail.html` — bloque `meta` actual
- `templates/base.html` — bloques `canonical`, `meta`
- `tests/unit/views/test_post_meta.py` — patrón de tests HTML SEO

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `post_meta_description(post)` — description alineada con og:description
- `post_social_image_url(post)` — image con companion OG / default
- `absolute_url()` — template global y helper Python
- `post_detail.html` — ya calcula `meta_description`, `social_image`, `canonical_url`

### Established Patterns
- Helpers SEO en `utils/seo_helpers.py`, expuestos vía `@app.template_global` en `app.py`
- Tests unitarios de helpers + tests de vista que assert strings en HTML
- `TestingConfig.SITE_URL = 'https://test.example.com'` para URLs deterministas

### Integration Points
- Añadir bloque `structured_data` en `base.html` `<head>`
- Extender `post_detail.html` sin duplicar lógica meta (reutilizar helper)

</code_context>

<specifics>
## Specific Ideas

Paridad de datos entre Open Graph y JSON-LD — mismos title/description/image/url que ya emiten meta tags.

</specifics>

<deferred>
## Deferred Ideas

- `publisher` Organization / logo — rich results avanzados; backlog SEO-09
- BreadcrumbList JSON-LD — requirement SEO-09 deferred
- JSON-LD `WebSite` en `/blog` — Phase 31 (SEO-07b)
- `@graph` combinando BlogPosting + WebSite — innecesario; fases separadas

</deferred>

---

*Phase: 30-blogposting-json-ld*
*Context gathered: 2026-05-28*
