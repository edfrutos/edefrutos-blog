# Flask Blog CMS

## What This Is

Blog personal con CMS integrado: entradas en Markdown, panel de administración, autenticación con aprobación de usuarios, exportación WordPress, listado con imágenes destacadas, formulario de contacto con CSRF y envío de correo vía Gmail. Imágenes optimizadas en JPEG+WebP+AVIF con entrega progresiva vía `<picture>`. SEO técnico completo: sitemap, robots, canonical, meta OG/Twitter, JSON-LD BlogPosting y WebSite. Schema versionado con Alembic; PostgreSQL validado en CI. La calidad se valida con pytest (unit + integración), Pyright strict, Playwright E2E y jobs CI opt-in (PostgreSQL, benchmarks).

## Core Value

Código que inspire confianza — type-safe, predecible, fácil de extender. Si el código es confiable, construir nuevas funcionalidades es placentero en lugar de arriesgado.

## Current State (post-v2.1, actualizado 2026-12-06)

- **Type safety:** Pyright strict en todo el código aplicación; CI Type Checking 0 errores
- **Tests:** 206 pytest por defecto (176 unit + 30 integración); opt-in 4 `e2e`, 3 `postgresql`, 4 `benchmark` — ver `.planning/codebase/TESTING.md`
- **CI:** `tests.yml` y `type-check.yml` en PR y push a `main`; `e2e.yml` en PR; `postgresql.yml` y `benchmarks.yml` manuales; todos admiten `workflow_dispatch`
- **DB:** Alembic baseline `f20baseline001`; `_init_database()` usa `upgrade()` en dev/prod; SQLite default en tests
- **PostgreSQL:** Integración opt-in vía `TEST_DATABASE_URL`; DEPLOY apéndices PG + migración SQLite→PG
- **Observabilidad:** structlog JSON en prod, Sentry opt-in, Redis rate limit opt-in
- **Seguridad:** Login `next=` validado (`utils/url_safe.py`); seed admin `admin123` solo con `development`/`testing` explícitos, fuera de ellos solo con `ADMIN_SEED_PASSWORD` (si no, `admin_seed_skipped`)
- **Imágenes:** Upload triple JPEG+WebP+AVIF; companion `.og.jpg` 1200×630; entrega `<picture>` AVIF→WebP→JPEG
- **SEO social:** Meta OG/Twitter en posts y listado `/blog`; `og:image` vía companion o default
- **SEO crawl:** `/sitemap.xml`, `/robots.txt`, `<link rel="canonical">` en rutas públicas (`/blog?page=N` canónica de sí misma)
- **SEO structured data:** JSON-LD `BlogPosting` en post detail; `@graph` WebSite + CollectionPage en `/blog` p1; `BreadcrumbList` en post detail y listado
- **SEO hreflang:** `<link rel="alternate" hreflang="es-ES"|"x-default">` self-referencing en `/blog`, `/post/<slug>`, `/contacto`
- **UI:** Admin, auth y público unificados bajo DESIGN.md — monolito `app.css`, macros Jinja, sin inline styles en scope v2.0; `admin-export.js` externo; audit WCAG 2.2 AA (fase 40)
- **Benchmarks:** Baseline en `.planning/intel/WEBP-ROUTE-BENCHMARKS.md`
- **Docker:** imagen `edefrutos/edefrutos-blog` (amd64 + arm64) con `FLASK_ENV=production`, `/app/instance` escribible; `run_flask.sh` la arranca en local en modo development con volumen

## Current Milestone: v2.2 Contenido asistido por IA y envío a sitios externos

**Goal:** Crear o mejorar entradas con IA (proveedor configurable, Anthropic por defecto), revisarlas y enviarlas a sitios WordPress externos configurados por dominio o subdominio. Siempre con revisión humana; sin IA ni destinos configurados, el blog funciona igual.

**Target features:**
- Capa `AIProvider` desactivable, con `AnthropicProvider` y `FakeProvider` para tests
- Borradores generados en streaming y asistente en el editor (reescribir, resumir, metadatos)
- Destinos WordPress con credenciales cifradas y protección SSRF
- Envío revisado con registro y reenvío idempotente

Detalle: `.planning/REQUIREMENTS.md`, `.planning/ROADMAP.md` (fases 43-47).

## Requirements

### Validated (v2.0)

- ✓ UI-01 — Foundation: tokens, componentes CSS, macros Jinja (fase 32)
- ✓ UI-02 — Auth templates — 5 pantallas auth-panel (fase 33)
- ✓ UI-03 — Perfil de usuario (fase 34)
- ✓ UI-04 — Admin dashboard (fase 35)
- ✓ UI-05 — Admin post form + modal imagen (fase 36)
- ✓ UI-06 — Admin users + user edit (fase 37)
- ✓ UI-07 — Admin export — JS externo, loading accesible (fase 38)
- ✓ UI-08 — Public templates polish (fase 39)
- ✓ A11Y-01 — Audit a11y cross-superficies + regresión tests (fase 40)

### Validated (v1.0 + v1.1)

- ✓ Type hints, Pyright CI por capas, UX, email, pytest — v1.0–v1.1

### Validated (v1.2)

- ✓ TYPE-06–09 — Pyright strict utils + views; sin `executionEnvironments`

### Validated (v1.3)

- ✓ TEST-10 — Infraestructura Playwright (`tests/e2e/`, marcador `e2e`)
- ✓ TEST-12 — Flujos E2E críticos (login, post, contacto)
- ✓ TEST-13 — CI E2E headless en PRs

### Validated (v1.4)

- ✓ INFRA-03–05, SEC-01/01b — Logging, Sentry, Redis rate limit, redirect seguro

### Validated (v1.5)

- ✓ PERF-01–01d — Pipeline WebP dual + entrega `<picture>`

### Validated (v1.6)

- ✓ INFRA-01/01b — Migrate Alembic como camino principal de schema
- ✓ INFRA-02/02b — PostgreSQL validado en CI + docs deploy
- ✓ TEST-11/11b — Benchmarks rutas críticas + baseline intel
- ✓ PERF-03/03b — AVIF en upload + entrega picture progresiva

### Validated (v1.7)

- ✓ SEO-01/02/03 — Meta Open Graph/Twitter + SITE_URL absoluto
- ✓ PERF-02/02b — Companion OG 1200×630 + meta apunta al asset generado

### Validated (v1.8)

- ✓ SEO-04 — Sitemap dinámico `/sitemap.xml`
- ✓ SEO-05 — `robots.txt` + canonical en rutas públicas
- ✓ SEO-06 — Meta OG/Twitter en listado `/blog`

### Validated (v1.9)

- ✓ SEO-07 — JSON-LD BlogPosting en post detail
- ✓ SEO-07b — JSON-LD WebSite + CollectionPage en listado `/blog`

### Validated (v2.1)

- ✓ SEO-08 — hreflang self-referencing (es-ES + x-default) en rutas públicas indexables — sin alternates reales, sitio sigue monolingüe (fase 41)
- ✓ SEO-09 — BreadcrumbList JSON-LD en post detail y listado `/blog` (fase 42)

## Context

**Stack:** Python 3.11, Flask, SQLAlchemy, SQLite/PostgreSQL/MariaDB, Pyright strict, pytest, Playwright, Pillow.

**Design:** `DESIGN.md`, `.impeccable/design.json`, registro product en admin/auth, registro brand en blog público.

**Testing:** `pytest.ini` excluye `e2e`, `postgresql`, `benchmark` por defecto.

**Planning:** Milestones v1.0–v2.1 archivados en `.planning/milestones/`. Activo: v2.2 (fases 43-47).

## Constraints

- **Tech Stack:** Flask + SQLAlchemy — sin migrar de framework
- **Python:** 3.11+
- **SQLite dev:** Default local; PostgreSQL opt-in vía env/CI
- **Pillow:** AVIF solo si codec disponible; JPEG fallback obligatorio
- **CI:** Nuevos checks como jobs paralelos opt-in

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Migrate antes de PG (v1.6) | Schema versionado antes de cambiar motor | ✓ Good |
| PG/benchmarks opt-in CI (v1.6) | No ralentizar gate default | ✓ Good |
| AVIF degradable (v1.6) | Entornos sin libavif siguen funcionan | ✓ Good |
| Pillow triple-output (v1.6) | Reutilizar pipeline v1.5 | ✓ Good |
| SITE_URL antes de meta tags (v1.7) | Crawlers exigen URLs absolutas | ✓ Good |
| OG companion sin backfill (v1.7) | Política v1.5/v1.6 para uploads | ✓ Good |
| Fallo OG no bloquea CMS (v1.7) | Resiliencia en upload/save admin | ✓ Good |
| Sitemap antes de schema JSON-LD (v1.8) | Crawl basics primero | ✓ Good |
| Canonical /blog sin paginación (v1.8) | Coherente con sitemap | ⚠️ Revisada 2026-12-05 |
| Canonical propio en /blog?page=N (2026-12-05) | Google desaconseja usar la página 1 como canonical de la serie; alinea canonical, hreflang y BreadcrumbList | ✓ Good |
| JSON-LD tras crawl basics (v1.9) | Rich results después de sitemap/robots | ✓ Good |
| @graph WebSite + CollectionPage (v1.9) | SEO-07b + semántica de listado | ✓ Good |
| JSON-LD solo en /blog p1 (v1.9) | Identidad sitio no cambia por paginación | ✓ Good |
| Helper Python + tojson (v1.9) | Testeable; paridad con meta OG | ✓ Good |
| CSS-only v2.0 (v2.0) | UI sin riesgo backend; paridad Impeccible | ✓ Good |
| Fases 32+ continúan numeración (v2.0) | Historial GSD coherente post-v1.9 | ✓ Good |
| Audit a11y al cierre v2.0 (v2.0) | WCAG 2.2 AA documentado + fixes P0/P1 | ✓ Good |
| hreflang self-referencing reducido (v2.1) | Sitio monolingüe — alternates reales inventarían URLs inexistentes | ✓ Good |
| Sin nivel "Blog" en breadcrumbs (v2.1) | `Inicio` y el listado son la misma URL en este sitio; nivel duplicado sería ruido | ✓ Good |
| Milestone v2.1 definido/ejecutado a mano (v2.1) | Plugin `/gsd-new-milestone` no disponible en este entorno; se siguió la convención `.planning/` manualmente | ✓ Good |
| IA con revisión humana obligatoria (v2.2) | La IA propone; publicar o enviar fuera es siempre decisión de un admin | — Pending |
| Proveedor de IA tras interfaz, Anthropic por defecto (v2.2) | Proveedor configurable sin acoplar vistas a un SDK; tests sin coste con `FakeProvider` | — Pending |
| Destinos externos WordPress, no multisitio (v2.2) | El trabajo se remite a sitios existentes en su dominio/subdominio | — Pending |

## Evolution

**Tras cada milestone:** revisar Core Value, Validated/Deferred, y estado en intel.

<details>
<summary>v2.1 milestone (archived)</summary>

SEO-08/09, fases 41–42. Ver `milestones/v2.1-ROADMAP.md`.

</details>

<details>
<summary>v2.0 milestone (archived)</summary>

UI-01–08, A11Y-01, fases 32–40. Ver `milestones/v2.0-ROADMAP.md` y `v2.0-phases/`.

</details>

<details>
<summary>v1.9 milestone (archived)</summary>

SEO-07/07b, fases 30–31. Ver `milestones/v1.9-ROADMAP.md` y `v1.9-phases/`.

</details>

<details>
<summary>v1.8 milestone (archived)</summary>

SEO-04–06, fases 27–29. Ver `milestones/v1.8-ROADMAP.md` y `v1.8-phases/`.

</details>

<details>
<summary>v1.7 milestone (archived)</summary>

SEO-01–03, PERF-02/02b, fases 24–26. Ver `milestones/v1.7-ROADMAP.md` y `v1.7-phases/`.

</details>

<details>
<summary>v1.6 milestone (archived)</summary>

INFRA-01/02, TEST-11, PERF-03, fases 20–23. Ver `milestones/v1.6-ROADMAP.md` y `v1.6-phases/`.

</details>

<details>
<summary>v1.5 milestone (archived)</summary>

PERF-01–01d, fases 17–19. Ver `milestones/v1.5-ROADMAP.md` y `v1.5-phases/`.

</details>

<details>
<summary>v1.4 milestone (archived)</summary>

INFRA-03–05, SEC-01, fases 13–16. Ver `milestones/v1.4-ROADMAP.md` y `v1.4-phases/`.

</details>

<details>
<summary>v1.3 milestone (archived)</summary>

TEST-10–13, Playwright, fases 10–12. Ver `milestones/v1.3-ROADMAP.md` y `v1.3-phases/`.

</details>

<details>
<summary>v1.2 milestone (archived)</summary>

TYPE-06–09, Olas A–C. Ver `milestones/v1.2-ROADMAP.md` y `v1.2-phases/`.

</details>

<details>
<summary>v1.1 milestone (archived)</summary>

pytest, CI tests. Ver `milestones/v1.1-ROADMAP.md`.

</details>

<details>
<summary>v1.0 milestone (archived)</summary>

Type hints, UX, email. Ver `milestones/v1.0-ROADMAP.md`.

</details>

---
*Last updated: 2026-08-14 — v2.1 SEO Semantic Enhancements shipped*
