# Phase 27: Dynamic sitemap - Context

**Gathered:** 2026-05-26
**Status:** Ready for planning

<domain>
## Phase Boundary

Exponer `/sitemap.xml` dinámico con URLs absolutas de posts publicados y páginas públicas clave (`/blog`, `/contacto`). Incluir `lastmod` cuando aplique. Sin `robots.txt`, sin canonical, sin meta OG en home/listado (fases 28–29).

</domain>

<decisions>
## Implementation Decisions

### URLs incluidas
- **D-01:** Incluir `/blog`, `/contacto` y cada post publicado (`/post/<slug>` con `is_published=True`).
- **D-02:** No incluir `/` (redirige a `/blog`), rutas `/auth/*`, `/admin/*`, `/api/*`, `/health`, `/metrics` ni `/info`.
- **D-03:** Solo `/blog` como URL de listado — no duplicar con `/`.

### Paginación
- **D-04:** No incluir URLs paginadas (`/blog?page=2+`). Solo la primera página del listado (`/blog` sin query string).

### Campo lastmod
- **D-05:** Posts: `lastmod` = `updated_at` del post (fecha de última edición).
- **D-06:** `/blog` y `/contacto`: `lastmod` = `max(updated_at)` entre posts publicados. Si no hay posts publicados, omitir `lastmod` en esas entradas estáticas.

### Formato XML
- **D-07:** Entradas mínimas: `<loc>` + `<lastmod>` cuando exista. Sin `changefreq` ni `priority`.
- **D-08:** Namespace y estructura válidos según protocolo sitemap.org (`urlset` estándar).
- **D-09:** Todas las `<loc>` usan `absolute_url()` sobre paths de `url_for('main.*')`.

### Entrega HTTP
- **D-10:** Ruta pública `/sitemap.xml` con `Content-Type: application/xml` (o `text/xml`).

### Tests
- **D-11:** Tests verifican XML parseable, presencia de URLs esperadas y `lastmod` en posts con `updated_at`.

### Claude's Discretion
- Implementación de generación XML (template Jinja, `xml.etree`, builder string).
- Headers de caché (`Cache-Control`) si procede.
- Orden de `<url>` en el documento (posts por `published_at` desc recomendado).
- Formato exacto de fecha ISO 8601 en `lastmod` (timezone UTC coherente con modelo).

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Requirements & roadmap
- `.planning/REQUIREMENTS.md` — SEO-04 acceptance criteria
- `.planning/ROADMAP.md` — Phase 27 success criteria

### Prior phase (URL foundation)
- `.planning/milestones/v1.7-phases/24-site-url-foundation/24-CONTEXT.md` — `SITE_URL`, `absolute_url()` decisions

### Code integration
- `utils/url_helpers.py` — `absolute_url()`, `normalize_site_url()`
- `views/main.py` — rutas `main.blog`, `main.contact`, `main.post_detail`
- `models/post.py` — `is_published`, `slug`, `updated_at`, `published_at`
- `app.py` — registro de `absolute_url` como template global (referencia de patrón)
- `tests/unit/utils/test_url_helpers.py` — patrón de tests unitarios con app context

### External protocol
- [Sitemaps.org protocol](https://www.sitemaps.org/protocol.html) — `urlset`, `loc`, `lastmod` format

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `absolute_url()` en `utils/url_helpers.py` y como `@app.template_global` — base para todas las `<loc>`.
- `Post.query.filter_by(is_published=True)` — mismo filtro que `views/main.py` blog y post_detail.
- `url_for('main.post_detail', slug=post.slug)`, `url_for('main.blog')`, `url_for('main.contact')` — paths canónicos.

### Established Patterns
- Blueprint `main_bp` para rutas públicas SEO-relevantes.
- Tests unitarios bajo `tests/unit/` con `TestingConfig.SITE_URL = 'https://test.example.com'`.
- Pyright strict + type hints en views y utils.

### Integration Points
- Nueva ruta en `views/main.py` (o módulo `utils/sitemap.py` invocado desde view).
- Registro en blueprint existente `main_bp`; sin cambios de templates HTML en esta fase.

</code_context>

<specifics>
## Specific Ideas

- Alineado con backlog SEO-04 diferido desde v1.7 (og-focused milestone).
- Preferencia explícita por sitemap mínimo y limpio — sin hints changefreq/priority.

</specifics>

<deferred>
## Deferred Ideas

- `robots.txt` y referencia al sitemap — Phase 28 (SEO-05)
- `<link rel="canonical">` — Phase 28
- Meta OG/Twitter en home y listado — Phase 29 (SEO-06)
- JSON-LD — SEO-07 backlog
- Incluir `/info` u otras páginas técnicas — fuera de scope acordado

</deferred>

---

*Phase: 27-dynamic-sitemap*
*Context gathered: 2026-05-26*
