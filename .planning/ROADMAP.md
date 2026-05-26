# Roadmap: Flask Blog CMS

## Milestones

- ✅ **v1.0 Type Safety & UX Enhancements** — Phases 1-3 (shipped 2026-05-20) — [archivo](milestones/v1.0-ROADMAP.md)
- ✅ **v1.1 Testing & Quality Foundation** — Phases 4-6 (shipped 2026-05-20) — [archivo](milestones/v1.1-ROADMAP.md)
- ✅ **v1.2 Type Safety Completion** — Phases 7-9 (shipped 2026-05-20) — [archivo](milestones/v1.2-ROADMAP.md)
- ✅ **v1.3 E2E & Browser Confidence** — Phases 10-12 (shipped 2026-05-21) — [archivo](milestones/v1.3-ROADMAP.md)
- ✅ **v1.4 Production Readiness & Observability** — Phases 13-16 (shipped 2026-05-21) — [archivo](milestones/v1.4-ROADMAP.md)
- ✅ **v1.5 Performance & Media** — Phases 17-19 (shipped 2026-05-22) — [archivo](milestones/v1.5-ROADMAP.md)
- ✅ **v1.6 Production Scale & Media Evolution** — Phases 20-23 (shipped 2026-05-22) — [archivo](milestones/v1.6-ROADMAP.md)
- ✅ **v1.7 SEO & OG Images** — Phases 24-26 (shipped 2026-05-26) — [archivo](milestones/v1.7-ROADMAP.md)
- 🚧 **v1.8 SEO Crawlability & Discovery** — Phases 27-29 (in progress)

## Active Work

**Milestone Goal:** Completar SEO técnico para crawlers: sitemap, robots, canonical y meta en home/listado.

| # | Phase | Goal | Requirements | Status |
|---|-------|------|--------------|--------|
| 27 | Dynamic sitemap | `sitemap.xml` con URLs absolutas de contenido publicado | SEO-04 | Complete |
| 28 | Robots & canonical | `robots.txt` + `<link rel="canonical">` en rutas públicas | SEO-05 | Complete |
| 29 | Listing meta tags | OG/Twitter en home y listado blog | SEO-06 | Complete |

## Phase Details

### Phase 27: Dynamic sitemap

**Goal:** Los buscadores descubren posts y páginas clave vía sitemap válido.

**Depends on:** Phase 26 (v1.7 — `SITE_URL`, URLs absolutas)

**Requirements:** SEO-04

**Success Criteria:**

1. Ruta `/sitemap.xml` (o equivalente registrado en Flask) devuelve XML válido con namespace sitemap estándar
2. Incluye URLs absolutas de posts `is_published=True`, `/blog`, home y contacto (u otras estáticas acordadas)
3. `lastmod` refleja `updated_at` o `published_at` del post cuando exista
4. Tests unitarios/integración verifican presencia de URLs y formato XML

**Plans:** 1/1 complete

### Phase 28: Robots & canonical

**Goal:** Crawlers reciben directivas claras y cada página pública declara su URL canónica.

**Depends on:** Phase 27

**Requirements:** SEO-05

**Success Criteria:**

1. `/robots.txt` referencia el sitemap con URL absoluta; reglas por defecto permiten indexación del blog
2. `base.html` (o bloque) emite `<link rel="canonical">` en home, blog, post detail y contacto
3. Canonical usa `absolute_url()` sin duplicar slash ni host incorrecto
4. Tests verifican robots.txt y canonical en al menos post + listado

**Plans:** 0/0 ready

### Phase 29: Listing meta tags

**Goal:** Compartir home o listado no queda sin preview social.

**Depends on:** Phase 28

**Requirements:** SEO-06

**Success Criteria:**

1. Home emite `og:title`, `og:description`, `og:url`, `og:type`, `og:image` y Twitter Card alineada
2. Listado `/blog` emite meta equivalentes (title/description acordes al sitio, no por post)
3. Reutiliza `seo_helpers` / `DEFAULT_OG_IMAGE` de v1.7
4. Tests de template o integración verifican tags en HTML de home y blog

**Plans:** 0/0 ready

<details>
<summary>✅ v1.7 SEO & OG Images (Phases 24-26) — SHIPPED 2026-05-26</summary>

| # | Phase | Goal | Status | Completed |
|---|-------|------|--------|-----------|
| 24 | Site URL foundation | `SITE_URL` + `absolute_url()` | Complete | 2026-05-26 |
| 25 | Social meta tags | OG + Twitter Card en post detail | Complete | 2026-05-26 |
| 26 | OG image pipeline | Companion `.og.jpg` 1200×630 + meta | Complete | 2026-05-26 |

Artefactos: [milestones/v1.7-phases/](milestones/v1.7-phases/)

</details>

<details>
<summary>✅ v1.6 Production Scale & Media Evolution (Phases 20-23) — SHIPPED 2026-05-22</summary>

| # | Phase | Goal | Status | Completed |
|---|-------|------|--------|-----------|
| 20 | Migrate production path | Alembic baseline + `_init_database` upgrade | Complete | 2026-05-22 |
| 21 | PostgreSQL readiness | PG 16 CI + DEPLOY docs | Complete | 2026-05-22 |
| 22 | Load benchmarks | pytest-benchmark opt-in + intel baseline | Complete | 2026-05-22 |
| 23 | AVIF pipeline | Triple-format upload + picture AVIF→WebP→JPEG | Complete | 2026-05-22 |

Artefactos: [milestones/v1.6-phases/](milestones/v1.6-phases/)

</details>

---
*Last updated: 2026-05-26 — v1.8 milestone started*
