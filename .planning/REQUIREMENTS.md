# Requirements: Flask Blog CMS

**Defined:** 2026-05-26
**Milestone:** v1.8 — SEO Crawlability & Discovery
**Core Value:** Código que inspire confianza — type-safe, predecible, fácil de extender

## v1.8 Requirements

### Crawl & Index (SEO)

- [x] **SEO-04**: El sitio expone `sitemap.xml` dinámico con URLs absolutas de posts publicados, listado blog y páginas estáticas relevantes; incluye `lastmod` cuando hay fecha de publicación/actualización
- [x] **SEO-05**: El sitio sirve `robots.txt` coherente con el sitemap; las plantillas públicas emiten `<link rel="canonical">` con URL absoluta en home, listado, detalle de post y contacto

### Social Meta (SEO)

- [x] **SEO-06**: Home y listado de blog emiten meta Open Graph y Twitter Card básicas (title, description, url, type) con URLs absolutas; reutilizan helpers y `DEFAULT_OG_IMAGE` de v1.7

## Future Requirements

Deferred a milestone futuro.

| ID | Requirement | Reason deferred |
|----|-------------|-----------------|
| SEO-07 | JSON-LD `BlogPosting` / `WebSite` | Schema markup; fase posterior a crawl basics |
| SEO-08 | hreflang / i18n SEO | Blog monolingüe español por ahora |
| UI-01 | UI Pro Max en admin/auth (sin emojis) | Mejora UX product; no bloqueante SEO |

## Out of Scope

| Feature | Reason |
|---------|--------|
| Google Search Console API / indexación automática | Fuera de alcance CMS |
| AMP o páginas paralelas móvil | SSR actual basta |
| SEO multilingüe | Una sola locale (`lang="es"`) |
| Reindex/backfill masivo de URLs históricas | Sitemap incluye posts publicados; sin job batch |
| Analytics de búsqueda integrado | No table stakes v1.8 |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| SEO-04 | Phase 27 | Complete |
| SEO-05 | Phase 28 | Complete |
| SEO-06 | Phase 29 | Complete |

**Coverage:**
- v1.8 requirements: 3 total
- Mapped to phases: 3
- Unmapped: 0 ✓

---
*Requirements defined: 2026-05-26*
*Last updated: 2026-05-26 after milestone v1.8 scoping*
