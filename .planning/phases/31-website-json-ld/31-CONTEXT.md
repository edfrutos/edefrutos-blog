# Phase 31: WebSite JSON-LD - Context

**Gathered:** 2026-05-28
**Status:** Ready for planning

<domain>
## Phase Boundary

Emitir JSON-LD `@graph` con `WebSite` + `CollectionPage` en el listado `/blog` (página 1 únicamente), reutilizando `site_meta_title()`, `site_meta_description()`, `site_listing_og_url()` y `default_og_image_url()`. Sin JSON-LD en admin/auth, contacto u otras rutas. Sin SearchAction ni BreadcrumbList.

</domain>

<decisions>
## Implementation Decisions

### Forma del schema
- **D-01:** `@graph` con dos entidades: `WebSite` (identidad del sitio) + `CollectionPage` (página del listado).
- **D-02:** `@context` = `https://schema.org` a nivel raíz del objeto graph.
- **D-03:** `@id` estables con fragmentos: `{listing_url}#website` y `{listing_url}#webpage` donde `listing_url` = `site_listing_og_url()`.
- **D-04:** `CollectionPage.isPartOf` referencia `{"@id": "{listing_url}#website"}`.

### Campos WebSite
- **D-05:** `name` = `site_meta_title()`; `description` = `site_meta_description()`; `url` = `site_listing_og_url()`.
- **D-06:** `image` = URL absoluta de `default_og_image_url()` (paridad con og:image del listado).
- **D-07:** `inLanguage` = `"es-ES"`.

### Campos CollectionPage
- **D-08:** `url` = mismo canonical del listado (`site_listing_og_url()`).
- **D-09:** `name` y `description` = mismos valores que WebSite (paridad meta OG).
- **D-10:** `inLanguage` = `"es-ES"`.

### Implementación
- **D-11:** Helper Python `site_listing_json_ld() -> dict[str, Any]` en `utils/seo_helpers.py` (retorna objeto con `@context` + `@graph`).
- **D-12:** Template global en `app.py` (patrón fase 30).
- **D-13:** `blog.html` rellena `{% block structured_data %}` solo cuando `posts.page == 1`.
- **D-14:** Sin JSON-LD en páginas paginadas (`?page=2+`) — identidad del sitio no cambia por paginación.

### Exclusiones
- **D-15:** Sin `potentialAction` / SearchAction — el blog no tiene buscador.
- **D-16:** Sin `publisher` Organization — deferred (SEO-09 / backlog).
- **D-17:** Solo `blog.html`; no `/`, contacto ni otras plantillas.

### Tests
- **D-18:** Unit test en `test_seo_helpers.py` — graph parseable, @type WebSite y CollectionPage, URLs absolutas, isPartOf link.
- **D-19:** Integration test GET `/blog` — JSON-LD presente, campos clave.
- **D-20:** Test GET `/blog?page=2` — ausencia de `application/ld+json` (o graph vacío no emitido).

### Claude's Discretion
- Orden de nodos dentro de `@graph` (WebSite primero recomendado).
- Usar `image` vs `logo` en WebSite — preferir `image` por alineación con og:image existente.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase 30 (inmediata upstream)
- `.planning/phases/30-blogposting-json-ld/30-CONTEXT.md` — patrón helper + structured_data block
- `.planning/phases/30-blogposting-json-ld/30-01-SUMMARY.md` — implementación BlogPosting

### SEO foundation
- `.planning/milestones/v1.8-phases/29-listing-meta-tags/29-CONTEXT.md` — meta OG listado
- `utils/seo_helpers.py` — `site_meta_*`, `site_listing_og_url`, `default_og_image_url`
- `templates/blog.html` — bloque meta existente

### Requirements
- `.planning/REQUIREMENTS.md` — SEO-07b

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `site_meta_title()`, `site_meta_description()`, `site_listing_og_url()`, `default_og_image_url()`
- Bloque `{% block structured_data %}` en `base.html` (vacío en blog.html hoy)
- Patrón `post_blogposting_json_ld()` + `| tojson` en post_detail

### Established Patterns
- Helpers en `utils/seo_helpers.py`, template globals en `app.py`
- Tests unitarios helper + integración HTML en `test_post_meta.py`
- `posts.page` disponible en `blog.html` para condicionar paginación

### Integration Points
- Extender `blog.html` con structured_data condicional (`posts.page == 1`)
- No cambios en views salvo que se prefiera flag explícito (no necesario)

</code_context>

<specifics>
## Specific Ideas

Paridad total con meta OG/Twitter del listado (fase 29) — mismos title, description, url e imagen en JSON-LD.

</specifics>

<deferred>
## Deferred Ideas

- SearchAction / potentialAction — sin buscador en el CMS
- BreadcrumbList — SEO-09 backlog
- Organization publisher con logo — backlog
- JSON-LD en `/contacto` u otras páginas estáticas
- Graph unificado BlogPosting + WebSite en una sola página — fases separadas por diseño

</deferred>

---

*Phase: 31-website-json-ld*
*Context gathered: 2026-05-28*
