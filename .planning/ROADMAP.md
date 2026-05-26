# Roadmap: Flask Blog CMS

## Milestones

- ✅ **v1.0 Type Safety & UX Enhancements** — Phases 1-3 (shipped 2026-05-20) — [archivo](milestones/v1.0-ROADMAP.md)
- ✅ **v1.1 Testing & Quality Foundation** — Phases 4-6 (shipped 2026-05-20) — [archivo](milestones/v1.1-ROADMAP.md)
- ✅ **v1.2 Type Safety Completion** — Phases 7-9 (shipped 2026-05-20) — [archivo](milestones/v1.2-ROADMAP.md)
- ✅ **v1.3 E2E & Browser Confidence** — Phases 10-12 (shipped 2026-05-21) — [archivo](milestones/v1.3-ROADMAP.md)
- ✅ **v1.4 Production Readiness & Observability** — Phases 13-16 (shipped 2026-05-21) — [archivo](milestones/v1.4-ROADMAP.md)
- ✅ **v1.5 Performance & Media** — Phases 17-19 (shipped 2026-05-22) — [archivo](milestones/v1.5-ROADMAP.md)
- ✅ **v1.6 Production Scale & Media Evolution** — Phases 20-23 (shipped 2026-05-22) — [archivo](milestones/v1.6-ROADMAP.md)
- ✅ **v1.7 SEO & OG Images** — Phases 24-26 (shipped 2026-05-26)

## Active Work

**Milestone v1.7 complete.** Run `/gsd-complete-milestone` to archive and plan next milestone.

| # | Phase | Goal | Requirements | Status |
|---|-------|------|--------------|--------|
| 24 | Site URL foundation | URLs absolutas y contexto SEO reutilizable | SEO-03 | Complete |
| 25 | Social meta tags | OG + Twitter Card en detalle de post | SEO-01, SEO-02 | Complete |
| 26 | OG image pipeline | Generar companion 1200×630 y enlazar en meta | PERF-02, PERF-02b | Complete |

## Phase Details

### Phase 24: Site URL foundation

**Goal:** El sitio puede construir URLs absolutas fiables para crawlers y meta tags.

**Depends on:** Phase 23 (v1.6 shipped)

**Requirements:** SEO-03

**Success Criteria:**

1. `Config.SITE_URL` (o equivalente) lee env con fallback documentado para desarrollo
2. Helper `absolute_url(path)` (o context processor) produce URLs absolutas sin doble slash
3. `.env.example` y README/DEPLOY mencionan `SITE_URL` para producción
4. Tests unitarios cubren normalización de base URL y paths relativos

**Plans:** 1/1 complete

**Status:** Complete (2026-05-26)

### Phase 25: Social meta tags

**Goal:** Al compartir un post, crawlers reciben título, descripción y URL canónicas vía Open Graph y Twitter Card.

**Depends on:** Phase 24

**Requirements:** SEO-01, SEO-02

**Success Criteria:**

1. `post_detail.html` (o bloque en `base.html`) emite `og:title`, `og:description`, `og:url`, `og:type=article`
2. Meta Twitter `summary_large_image` con title, description e image placeholder (wire en fase 26)
3. `og:description` usa `post.summary` o extracto truncado del contenido
4. Tests de template o integración verifican presencia de tags en HTML de post publicado

**Plans:** 1/1 complete

**Status:** Complete (2026-05-26)

### Phase 26: OG image pipeline

**Goal:** Cada post con imagen destacada obtiene un asset OG optimizado referenciado en meta tags.

**Depends on:** Phase 25

**Requirements:** PERF-02, PERF-02b

**Success Criteria:**

1. Pipeline Pillow genera `.og.jpg` (1200×630, crop/fit documentado) al subir o cambiar featured image en admin
2. `og:image` y `twitter:image` apuntan al companion OG con URL absoluta cuando existe
3. Asset OG por defecto del sitio (`static/...`) cuando el post no tiene featured image
4. Tests unitarios del generador OG y al menos un test de integración admin→meta HTML

**Plans:** 1/1 complete

Plans:
- [x] 26-01-PLAN.md — OG generate/sync + seo_helpers + admin hooks + tests

**Status:** Complete (2026-05-26)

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
*Last updated: 2026-05-21 — v1.7 milestone started*
