# Requirements: Flask Blog CMS

**Defined:** 2026-05-27
**Milestone:** v1.9 — SEO Structured Data
**Core Value:** Código que inspire confianza — type-safe, predecible, fácil de extender

## v1.9 Requirements

### Structured Data (SEO)

- [x] **SEO-07**: Las páginas de post publicado emiten JSON-LD `BlogPosting` válido con title, description, url, image, datePublished y dateModified en URLs absolutas
- [x] **SEO-07b**: El listado `/blog` emite JSON-LD `WebSite` (o `CollectionPage` + `WebSite` en graph) con name, url y descripción del sitio

## Future Requirements

Deferred a milestone futuro.

| ID | Requirement | Reason deferred |
|----|-------------|-----------------|
| SEO-08 | hreflang / i18n SEO | Blog monolingüe español por ahora |
| UI-01 | UI Pro Max en admin/auth (sin emojis) | Mejora UX product; milestone UX separado |
| SEO-09 | BreadcrumbList JSON-LD | Nice-to-have tras BlogPosting/WebSite |

## Out of Scope

| Feature | Reason |
|---------|--------|
| Google Rich Results Test API automatizado | Validación manual + tests unitarios de JSON suficientes |
| Schema FAQ/HowTo | No contenido estructurado en el CMS |
| hreflang / multilingüe | Una sola locale (`lang="es"`) |
| JSON-LD en admin/auth | Rutas no indexables |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| SEO-07 | Phase 30 | Complete |
| SEO-07b | Phase 31 | Complete |

**Coverage:**
- v1.9 requirements: 2 total
- Mapped to phases: 2
- Unmapped: 0 ✓

---
*Requirements defined: 2026-05-27*
*Last updated: 2026-05-27 after milestone v1.9 scoping*
