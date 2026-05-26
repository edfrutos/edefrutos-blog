# Requirements: Flask Blog CMS

**Defined:** 2026-05-21
**Milestone:** v1.7 — SEO & OG Images
**Core Value:** Código que inspire confianza — type-safe, predecible, fácil de extender

## v1.7 Requirements

### Social Meta (SEO)

- [x] **SEO-01**: Páginas de detalle de post emiten meta Open Graph completas (`og:title`, `og:description`, `og:url`, `og:type`, `og:image`) con URLs absolutas
- [x] **SEO-02**: Páginas de detalle de post emiten Twitter Card (`twitter:card`, `twitter:title`, `twitter:description`, `twitter:image`) alineadas con Open Graph
- [x] **SEO-03**: `SITE_URL` configurable vía env/documentada en `.env.example`; helpers generan URLs absolutas para meta tags y og:image

### OG Image Generation (PERF)

- [x] **PERF-02**: Al guardar o actualizar imagen destacada de un post, el pipeline genera companion OG 1200×630 px (ratio estándar social) desde la featured image
- [x] **PERF-02b**: Meta `og:image` y `twitter:image` apuntan al asset OG generado cuando existe; si no hay featured image, usan imagen OG por defecto del sitio

## Future Requirements

Deferred a milestone futuro.

| ID | Requirement | Reason deferred |
|----|-------------|-----------------|
| SEO-04 | `sitemap.xml` dinámico | Fuera del alcance og-focused; milestone SEO ampliado |
| SEO-05 | `robots.txt` y canonical en todas las rutas | Idem |
| SEO-06 | Meta tags en listado blog e home | Prioridad en share de posts individuales |

## Out of Scope

| Feature | Reason |
|---------|--------|
| Re-procesar OG para uploads históricos | Misma política v1.5/v1.6: solo imágenes nuevas o editadas |
| Editor visual de plantilla OG | Complejidad alta; composición automática desde featured basta |
| CDN / proxy de imágenes OG | Estáticos servidos como el resto de uploads |
| Analytics de shares (Facebook Debugger API) | No table stakes para v1.7 |
| sitemap.xml / robots.txt | Usuario eligió og-focused, no SEO ampliado |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| SEO-03 | Phase 24 | Complete |
| SEO-01, SEO-02 | Phase 25 | Complete |
| PERF-02, PERF-02b | Phase 26 | Complete |

**Coverage:**
- v1.7 requirements: 5 total
- Mapped to phases: 5
- Unmapped: 0 ✓

---
*Requirements defined: 2026-05-21*
*Last updated: 2026-05-21 after milestone v1.7 scoping*
