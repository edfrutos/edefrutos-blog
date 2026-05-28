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
- ✅ **v1.8 SEO Crawlability & Discovery** — Phases 27-29 (shipped 2026-05-26) — [archivo](milestones/v1.8-ROADMAP.md)
- 🚧 **v1.9 SEO Structured Data** — Phases 30-31 (in progress)

## Active Work

**Milestone Goal:** Rich results con JSON-LD BlogPosting y WebSite reutilizando helpers SEO existentes.

| # | Phase | Goal | Requirements | Status |
|---|-------|------|--------------|--------|
| 30 | BlogPosting JSON-LD | Schema `BlogPosting` en detalle de post | SEO-07 | Complete |
| 31 | WebSite JSON-LD | Schema `WebSite` en listado `/blog` | SEO-07b | Complete |

## Phase Details

### Phase 30: BlogPosting JSON-LD

**Goal:** Google y otros consumidores entienden cada artículo como `BlogPosting`.

**Depends on:** Phase 29 (v1.8 — meta OG, canonical, SITE_URL)

**Requirements:** SEO-07

**Success Criteria:**

1. `post_detail.html` incluye `<script type="application/ld+json">` con `@type: BlogPosting`
2. Campos mínimos: `headline`, `description`, `url`, `image`, `datePublished`, `dateModified`, `author` (Person o name)
3. URLs e imagen absolutas vía `absolute_url()` / `post_social_image_url()`
4. Tests verifican JSON parseable y presencia de campos clave en HTML de post publicado

**Plans:** 0/0 ready

### Phase 31: WebSite JSON-LD

**Goal:** El sitio declara identidad global en el listado principal.

**Depends on:** Phase 30

**Requirements:** SEO-07b

**Success Criteria:**

1. `blog.html` incluye JSON-LD `WebSite` con `name`, `url`, `description`
2. `url` = canonical del listado (`absolute_url(url_for('main.blog'))`)
3. Reutiliza `site_meta_title()` / `site_meta_description()` de v1.8
4. Tests verifican JSON en GET `/blog`

**Plans:** 1/1 ready

<details>
<summary>✅ v1.8 SEO Crawlability & Discovery (Phases 27-29) — SHIPPED 2026-05-26</summary>

| # | Phase | Goal | Status | Completed |
|---|-------|------|--------|-----------|
| 27 | Dynamic sitemap | `sitemap.xml` dinámico | Complete | 2026-05-26 |
| 28 | Robots & canonical | `robots.txt` + canonical | Complete | 2026-05-26 |
| 29 | Listing meta tags | OG/Twitter en `/blog` | Complete | 2026-05-26 |

Artefactos: [milestones/v1.8-phases/](milestones/v1.8-phases/)

</details>

<details>
<summary>✅ v1.7 SEO & OG Images (Phases 24-26) — SHIPPED 2026-05-26</summary>

| # | Phase | Goal | Status | Completed |
|---|-------|------|--------|-----------|
| 24 | Site URL foundation | `SITE_URL` + `absolute_url()` | Complete | 2026-05-26 |
| 25 | Social meta tags | OG + Twitter en post detail | Complete | 2026-05-26 |
| 26 | OG image pipeline | Companion `.og.jpg` | Complete | 2026-05-26 |

Artefactos: [milestones/v1.7-phases/](milestones/v1.7-phases/)

</details>

---
*Last updated: 2026-05-27 — v1.9 milestone started*
