# Milestones

## v2.2 Contenido asistido por IA y envío a sitios externos (Shipped: 2026-12-20)

**Phases:** 6 (43–48) | **Plans:** 9 | **Requirements:** 19 (AI-01..05, GEN-01..06, DEST-01..04, SEND-01..04)

**Goal:** Crear o mejorar entradas con IA, revisarlas y enviarlas a sitios WordPress externos. La IA nunca publica sola; sin IA ni destinos, el blog funciona igual.

**Key accomplishments:**

- Capa `utils/ai/` desactivable: `AnthropicProvider` y `FakeProvider` (fase 43)
- Borradores en streaming, también desde una URL o un texto pegado (fases 44 y 48)
- Asistente en el editor con propuestas para aceptar o descartar (fase 45)
- Destinos WordPress con credenciales cifradas y protección SSRF; envío con registro y reenvío (fases 46 y 47)
- Puesta en producción en `blog.efjdev.com` (Docker en Plesk), con correo por SMTPS

**Stats:** 569 tests + 12 E2E; Pyright 0 errores; timeline 2026-12-06 → 2026-12-20

**Archives:**

- [Roadmap](milestones/v2.2-ROADMAP.md) · [Requirements](milestones/v2.2-REQUIREMENTS.md) · [Auditoría](milestones/v2.2-MILESTONE-AUDIT.md) · [UAT](milestones/v2.2-UAT.md)
- Phase artifacts en [milestones/v2.2-phases/](milestones/v2.2-phases/)

---

## v2.1 SEO Semantic Enhancements (Shipped: 2026-08-14)

**Phases:** 2 (41–42) | **Plans:** 2 | **Requirements:** SEO-08, SEO-09

**Goal:** Completar señales SEO estructuradas pendientes desde v1.9: hreflang self-referencing y BreadcrumbList JSON-LD, sin romper el JSON-LD BlogPosting/WebSite existente.

**Delivered:** `{% block hreflang %}` self-referencing (es-ES + x-default) en `/blog`, `/post/<slug>`, `/contacto`; helpers `breadcrumb_list_json_ld()`/`blog_breadcrumb_json_ld()`/`post_breadcrumb_json_ld()` en `utils/seo_helpers.py` con `BreadcrumbList` en listado y detalle de post; 183 tests unitarios (+6 sobre v2.0).

**Key accomplishments:**

- Fase 41: hreflang self-referencing coherente con `canonical` existente, incl. `/blog` paginado (SEO-08)
- Fase 42: `BreadcrumbList` reflejando jerarquía real (`Inicio` = listado, sin nivel "Blog" redundante); reutiliza `absolute_url()` y patrón helper Python + `| tojson` de v1.9 (SEO-09)

**Stats:** 2 phases, 2 plans; timeline 2026-08-14 (mismo día — implementación directa sin ronda de research/discusión GSD)

**Archives:**

- [Roadmap](milestones/v2.1-ROADMAP.md) · [Requirements](milestones/v2.1-REQUIREMENTS.md)

**Pre-flight:** Plugin `/gsd-new-milestone` no disponible en este entorno; milestone definido y ejecutado manualmente siguiendo la convención de `.planning/`. No hay artefactos de fase (CONTEXT/RESEARCH/PLAN/SUMMARY) — solo código + tests + docs de planning. Requirements 2/2 complete.

---

## v2.0 UI Pro Max (Shipped: 2026-05-29)

**Phases:** 9 (32–40) | **Plans:** 21 | **Requirements:** UI-01–08, A11Y-01

**Goal:** Unificar admin, auth y superficies públicas bajo DESIGN.md e Impeccable — sin emojis, sin inline styles, WCAG 2.2 AA.

**Delivered:** Monolito `app.css` con tokens y secciones Admin/Auth/Public; macros `page_header`/`empty_state`; migración completa de templates v2.0; audit a11y con `40-VERIFICATION.md` y fixes export/landmarks.

**Key accomplishments:**

- Fase 32: tokens spacing/radius, `.admin-*`/`.auth-*`, macros Jinja, piloto login (UI-01)
- Fases 33–34: auth-panel en 5 pantallas + perfil con avatar y toggles WCAG (UI-02, UI-03)
- Fases 35–38: admin dashboard, post form + modal CSS, users, export + `admin-export.js` (UI-04–07)
- Fase 39: blog/contact/errors/post_detail/index brand sin regresión SEO (UI-08)
- Fase 40: checklist WCAG 2.2 AA, focus export summary, a11y JS/template fixes, 144 tests unit (A11Y-01)

**Stats:** 9 phases, 21 plans; timeline 2026-05-21 → 2026-05-29

**Archives:**

- [Roadmap](milestones/v2.0-ROADMAP.md) · [Requirements](milestones/v2.0-REQUIREMENTS.md)
- Phase artifacts en [milestones/v2.0-phases/](milestones/v2.0-phases/)

**Pre-flight:** No milestone audit file; all phase summaries present; requirements 9/9 complete.

---


## v1.9 SEO Structured Data (Shipped: 2026-05-28)

**Phases:** 2 (30–31) | **Plans:** 2 | **Requirements:** SEO-07, SEO-07b

**Goal:** Rich results con JSON-LD: `BlogPosting` en posts y `@graph` WebSite + CollectionPage en listado.

**Delivered:** `post_blogposting_json_ld()` en post detail; `site_listing_json_ld()` en `/blog` p1; bloque `structured_data` reutilizable; 112 tests unitarios.

**Key accomplishments:**

- `post_blogposting_json_ld()`, bloque `structured_data`, paridad meta OG (Phase 30)
- `site_listing_json_ld()` @graph WebSite + CollectionPage, condicional paginación (Phase 31)
- Patrón helper Python + `| tojson` consistente en fases 30–31

**Stats:** 38 files, ~1414 insertions (f614300..a76706f, 16 commits)

**Archives:**

- [Roadmap](milestones/v1.9-ROADMAP.md) · [Requirements](milestones/v1.9-REQUIREMENTS.md)
- Phase artifacts en [milestones/v1.9-phases/](milestones/v1.9-phases/) — 30, 31

**Pre-flight:** No milestone audit file; all phase summaries present; requirements 2/2 complete.

---

## v1.8 SEO Crawlability & Discovery (Shipped: 2026-05-26)

**Phases:** 3 (27–29) | **Plans:** 3 | **Requirements:** SEO-04, SEO-05, SEO-06

**Goal:** Completar SEO técnico para crawlers: sitemap, robots/canonical y meta social en home/listado.

**Delivered:** `/sitemap.xml` dinámico; `/robots.txt` con Sitemap; `<link rel="canonical">` en blog/contacto/posts; meta OG/Twitter en `/blog`.

**Key accomplishments:**

- `utils/sitemap.py`, ruta `/sitemap.xml`, lastmod por `updated_at` (Phase 27)
- `utils/robots.py`, canonical en templates públicas, paginación apunta a `/blog` (Phase 28)
- Helpers `site_meta_*`, meta OG/Twitter `og:type=website` en listado (Phase 29)

**Stats:** 32 files, ~1266 insertions (a41799e..f614300, 11 commits)

**Archives:**

- [Roadmap](milestones/v1.8-ROADMAP.md) · [Requirements](milestones/v1.8-REQUIREMENTS.md)
- Phase artifacts en [milestones/v1.8-phases/](milestones/v1.8-phases/) — 27, 28, 29

**Pre-flight:** No milestone audit file; all phase summaries present; requirements 3/3 complete.

---

## v1.7 SEO & OG Images (Shipped: 2026-05-26)

**Phases:** 3 (24–26) | **Plans:** 3 | **Requirements:** SEO-01/02/03, PERF-02/02b

**Goal:** Mejorar previews en redes sociales con meta Open Graph/Twitter y og:image auto-generada desde la imagen destacada.

**Delivered:** `SITE_URL` + helper `absolute_url`; meta OG/Twitter en detalle de post; pipeline companion `.og.jpg` 1200×630 en upload y guardado admin.

**Key accomplishments:**

- `Config.SITE_URL`, `utils/url_helpers.py`, template global `absolute_url` (Phase 24)
- `utils/seo_helpers.py`, bloque meta en `post_detail.html`, imagen OG default (Phase 25)
- `utils/og_image.py`, hooks admin upload/save, meta apunta a `.og.jpg` (Phase 26)

**Stats:** 25 files, ~785 insertions (be3a2be..HEAD, 3 commits)

**Archives:**

- [Roadmap](milestones/v1.7-ROADMAP.md) · [Requirements](milestones/v1.7-REQUIREMENTS.md)
- Phase artifacts en [milestones/v1.7-phases/](milestones/v1.7-phases/) — 24, 25, 26

**Pre-flight:** No milestone audit file; all phase summaries present; requirements 5/5 complete.

---

## v1.6 Production Scale & Media Evolution (Shipped: 2026-05-22)

**Phases:** 4 (20–23) | **Plans:** 4 | **Requirements:** INFRA-01/01b, INFRA-02/02b, TEST-11/11b, PERF-03/03b

**Goal:** Escalar base de datos con migraciones versionadas y PostgreSQL, medir impacto WebP con benchmarks, y extender pipeline de imágenes con AVIF.

**Delivered:** Alembic baseline + upgrade path; PostgreSQL 16 en CI opt-in; pytest-benchmark rutas críticas con intel baseline; upload triple JPEG/WebP/AVIF y `<picture>` progresivo.

**Key accomplishments:**

- `_init_database()` + baseline `f20baseline001` — schema vía `flask db upgrade` (Phase 20)
- `create_pg_app`, marker `postgresql`, workflow `postgresql.yml`, DEPLOY PG (Phase 21)
- Suite `tests/benchmarks/`, intel `WEBP-ROUTE-BENCHMARKS.md`, CI smoke (Phase 22)
- `OptimizedImageVariants.avif`, entrega AVIF→WebP→JPEG en macro y Markdown (Phase 23)

**Stats:** 62 files, ~2900 insertions (v1.5..HEAD, 20 commits)

**Archives:**

- [Roadmap](milestones/v1.6-ROADMAP.md) · [Requirements](milestones/v1.6-REQUIREMENTS.md)
- Phase artifacts en [milestones/v1.6-phases/](milestones/v1.6-phases/) — 20, 21, 22, 23

**Pre-flight:** No milestone audit file; all phase summaries present; requirements 8/8 complete.

---

## v1.5 Performance & Media (Shipped: 2026-05-22)

**Phases:** 3 (17–19) | **Plans:** 3 | **Requirements:** PERF-01, PERF-01b, PERF-01c, PERF-01d

**Goal:** Reducir peso de imágenes y mejorar LCP con WebP auto-generado en uploads y entrega `<picture>` en frontend.

**Delivered:** Pipeline Pillow dual JPEG+WebP ≤200KB; upload admin persiste par `.jpg`/`.webp`; macro Jinja + post-proceso Markdown con `<picture>` y fallback JPEG.

**Key accomplishments:**

- API dual-output en `image_helpers` con wrapper JPEG retrocompatible (Phase 17)
- Upload EasyMDE guarda companion WebP + helper `webp_url_for_jpeg` (Phase 18)
- Entrega pública WebP vía `<picture>` en listado y contenido Markdown (Phase 19)

**Stats:** 26 files, ~1950 insertions (feat 17-01 → phase-19 complete)

**Archives:**

- [Roadmap](milestones/v1.5-ROADMAP.md) · [Requirements](milestones/v1.5-REQUIREMENTS.md)
- Phase artifacts en [milestones/v1.5-phases/](milestones/v1.5-phases/) — 17, 18, 19

**Pre-flight:** No milestone audit file; all phase summaries present; requirements 4/4 complete.

---

## v1.4 Production Readiness & Observability (Shipped: 2026-05-21)

**Phases:** 4 (13–16) | **Plans:** 8 | **Requirements:** INFRA-03/04/05, SEC-01

**Goal:** Preparar la app para producción con logs estructurados, monitorización de errores, rate limiting fiable multi-worker y hardening de seguridad.

**Delivered:** structlog unificado + request_id, Sentry opt-in, Redis rate limit opt-in con fallback in-memory, validación `next=` en login con regresión HTTP.

**Key accomplishments:**

- structlog JSON en prod, console en dev; migración admin/mail; handler 500 con structlog (INFRA-03)
- Sentry opt-in vía `SENTRY_DSN`, capture 500 + tag request_id (INFRA-04)
- Rate limit Redis compartido multi-worker; fakeredis tests (INFRA-05)
- `is_safe_redirect_target` + hidden next en login; tests integración SEC-01b

**Archives:**

- [Roadmap](milestones/v1.4-ROADMAP.md) · [Requirements](milestones/v1.4-REQUIREMENTS.md)
- [Phase artifacts](milestones/v1.4-phases/) — 13, 14, 15, 16

**Pre-flight:** No milestone audit file; all phase summaries present; requirements 10/10 complete.

---

## v1.3 E2E & Browser Confidence (Shipped: 2026-05-21)

**Phases:** 3 (10–12) | **Plans:** 7 | **Requirements:** TEST-10, TEST-12, TEST-13

**Goal:** Validar flujos críticos en navegador real y ejecutarlos en CI sin regresionar pytest ni Pyright.

**Delivered:** Playwright + pytest-playwright, `tests/e2e/` con servidor efímero, smoke + login + publicar post + contacto, workflow `e2e.yml` en paralelo a tests y type-check.

**Key accomplishments:**

- Infra E2E: marcador `e2e`, conftest `live_server`, smoke home/blog (TEST-10)
- Flujos browser: CSRF on, `logged_in_page`, EasyMDE publish, contacto con mock mail (TEST-12)
- CI: `playwright install --with-deps chromium` + 4 tests headless en cada PR (TEST-13)

**Archives:**

- [Roadmap](milestones/v1.3-ROADMAP.md) · [Requirements](milestones/v1.3-REQUIREMENTS.md)
- [Phase artifacts](milestones/v1.3-phases/) — 10, 11, 12

**Pre-flight:** No milestone audit file; all phase summaries present; requirements 3/3 complete.

---

## v1.2 Type Safety Completion (Shipped: 2026-05-20)

**Phases:** 3 (7–9) | **Requirements:** TYPE-06–09

**Goal:** Pyright strict en `views/` y `utils/` sin `executionEnvironments` relajados; CI 0 errores.

**Delivered:** Olas A–C; `strict[]` completo; `pyright` 0 errores; workflows Tests + Type Checking en verde.

**Archives:**

- [Roadmap](milestones/v1.2-ROADMAP.md) · [Requirements](milestones/v1.2-REQUIREMENTS.md)
- [Phase artifacts](milestones/v1.2-phases/) — 07, 08, 09
- [Pyright rollout](intel/PYRIGHT-ROLLOUT.md)

---

## v1.1 Testing & Quality Foundation (Shipped: 2026-05-20)

**Phases:** 3 (4–6) | **Plans:** 8 | **Commits:** 17 (v1.0..HEAD)

**Delivered:** Infraestructura pytest, 53 tests (unit + integration), cobertura 96.9% en models/utils, CI pytest en PRs paralelo a Pyright.

**Key accomplishments:**

- `pytest.ini`, `tests/conftest.py`, batería funcional migrada (31 checks, TEST-02)
- Tests unitarios User/Post y utils (markdown, image, rate_limit) con gate ≥70%
- Integración CSRF/login, contacto con mock mail, health con config explícita
- `.github/workflows/tests.yml` — `pytest tests/ --cov-fail-under=70` en cada PR

**Archives:**

- [Roadmap](milestones/v1.1-ROADMAP.md)
- [Requirements](milestones/v1.1-REQUIREMENTS.md)
- [Phase artifacts](milestones/v1.1-phases/) — 04-infraestructura-pytest, 05-cobertura-unitaria, 06-integracion-y-ci

### Known Gaps

- *(ninguno crítico; TYPE-06 cerrado en v1.2)*

---

## v1.0 Type Safety & UX Enhancements (Shipped: 2026-05-20)

**Phases:** 3 | **Plans:** 12 | **Commits:** ~78 (17–20 May 2026)

**Delivered:** Base type-safe con Pyright strict, listado blog con imágenes destacadas, formulario de contacto seguro, y sistema de email Gmail con cola en background y health checks.

**Key accomplishments:**

- SQLAlchemy 2.0 `Mapped[]` en modelos + Pyright strict con CI
- Views tipadas con `ResponseReturnValue` (auth, admin, main, api)
- CSRF global Flask-WTF + formulario `/contacto` con honeypot y rate limit
- `featured_image_url` desde Markdown + layout 40/60 + uploads JPEG ≤200KB
- Cola email unificada, `/health/email`, documentación Gmail App Password

**Archives:**

- [Roadmap](milestones/v1.0-ROADMAP.md)
- [Requirements](milestones/v1.0-REQUIREMENTS.md)
- [Phase artifacts](milestones/v1.0-phases/) — 01-type-hints-foundation, 02-ux-features

---
