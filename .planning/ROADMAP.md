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

## Active Work

Sin milestone activo. Ejecutar `/gsd-new-milestone` para planificar v1.9+.

<details>
<summary>✅ v1.8 SEO Crawlability & Discovery (Phases 27-29) — SHIPPED 2026-05-26</summary>

| # | Phase | Goal | Status | Completed |
|---|-------|------|--------|-----------|
| 27 | Dynamic sitemap | `sitemap.xml` dinámico con URLs absolutas | Complete | 2026-05-26 |
| 28 | Robots & canonical | `robots.txt` + `<link rel="canonical">` | Complete | 2026-05-26 |
| 29 | Listing meta tags | OG/Twitter en home y listado `/blog` | Complete | 2026-05-26 |

Artefactos: [milestones/v1.8-phases/](milestones/v1.8-phases/)

</details>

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
*Last updated: 2026-05-26 after v1.8 milestone shipped*
