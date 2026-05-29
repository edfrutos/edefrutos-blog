# Retrospective: Flask Blog CMS

## Milestone: v1.0 — Type Safety & UX Enhancements

**Shipped:** 2026-05-20  
**Phases:** 3 | **Plans:** 12

### What Was Built

- Fundación type-safe (Pyright strict, SQLAlchemy 2.0, CI)
- UX: imágenes destacadas, contacto, CSRF, optimización de uploads
- Email: cola unificada, health endpoints, Gmail documentado

### What Worked

- Fases en olas con planes GSD ejecutables en paralelo (02-01 + 02-02)
- Patrones reutilizados entre fases (Flask-WTF, threading mail)
- Verificación post-ejecución detectó CSRF y `ADMIN_EMAIL` antes de producción

### What Was Inefficient

- `REQUIREMENTS.md` desincronizado (TYPE-* sin marcar hasta el cierre)
- Phase 3 sin PLAN.md formal — implementación directa
- Hook pre-commit sensible a patrones en archivos de verificación funcional

### Patterns Established

- `enqueue_message()` para todo SMTP async
- `ADMIN_EMAIL` con fallback a `MAIL_USERNAME`
- CSRF: `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">`

### Key Lessons

- Configurar `ADMIN_EMAIL` explícitamente en `.env.example` evita falsos positivos de “contacto OK”
- Revisión de código post-fase encontró bugs críticos que tests no cubrían
- Milestone audit antes de `complete-milestone` reduce deuda de documentación

## Milestone: v1.3 — E2E & Browser Confidence

**Shipped:** 2026-05-21  
**Phases:** 3 | **Plans:** 7

### What Was Built

- Playwright en repo con suite separada (`tests/e2e/`, marcador `e2e`)
- E2E: smoke, login admin, publicar post, formulario contacto
- GitHub Actions `e2e.yml` headless en PRs

### What Worked

- Reutilizar patrones de integración HTTP (CSRF, mock mail, seed admin)
- Servidor Werkzeug efímero evita acoplar E2E al puerto de desarrollo
- Job CI paralelo mantiene gates existentes intactos

### What Was Inefficient

- Intento inicial de `fill()` en input CSRF hidden (Playwright exige visibilidad)
- `gsd-tools audit-open` / `milestone complete` con bug en runtime Node 25
- Fase 12 ejecutada sin planes previos (planes creados inline en execute)

### Patterns Established

- Login E2E: solo username/password + submit (token hidden automático)
- Comando E2E: `pytest -o addopts="-ra" -m e2e tests/e2e/`
- CI: `playwright install --with-deps chromium`

### Key Lessons

- Browser tests deben confiar en el DOM del formulario, no re-escribir campos hidden
- Documentar conflicto `addopts` vs `-m e2e` en README evita confusión local/CI

## Milestone: v1.5 — Performance & Media

**Shipped:** 2026-05-22  
**Phases:** 3 | **Plans:** 3

### What Was Built

- API dual JPEG+WebP en `image_helpers` con presupuesto ≤200KB
- Upload admin persiste par `.jpg` + `.webp`; helper `webp_url_for_jpeg`
- Macro Jinja + post-proceso Markdown emiten `<picture>` con fallback JPEG

### What Worked

- Pipeline en tres fases secuenciales (helper → upload → frontend) con contratos claros
- Helper compartido `build_responsive_image_html` evita duplicar markup picture
- Degradación graceful si WebP falla en upload (JPEG sigue disponible)

### What Was Inefficient

- `gsd-tools audit-open` sigue roto en Node 26 (`ReferenceError: output is not defined`)
- Artefactos VERIFICATION/REVIEW bloqueados ocasionalmente por git-secrets en commits
- Tabla Progress en ROADMAP desincronizada hasta el cierre del milestone

### Patterns Established

- `optimize_image_variants_for_upload()` como API central de variantes
- `webp_url_for_jpeg(relative_path)` — companion lookup solo para `uploads/*.jpg`
- Macro `responsive_image` + template global para Jinja

### Key Lessons

- Entrega progresiva (solo uploads nuevos) evita migración batch costosa
- Post-proceso Markdown con regex de tag `<img>` completo es más robusto que reemplazar solo URL
- Mantener JSON EasyMDE en URL `.jpg` preserva compatibilidad con contenido existente

## Milestone: v1.6 — Production Scale & Media Evolution

**Shipped:** 2026-05-22  
**Phases:** 4 | **Plans:** 4

### What Was Built

- Alembic baseline users/posts + `_init_database()` upgrade en dev/prod
- PostgreSQL 16 integración opt-in (psycopg, `create_pg_app`, CI service container)
- pytest-benchmark rutas `/`, `/blog`, post con imagen; intel baseline JPEG vs WebP
- Pipeline AVIF: upload triple-format + `<picture>` AVIF→WebP→JPEG

### What Worked

- Secuencia Migrate → PG → benchmarks → AVIF respetó dependencias reales
- Patrón marker opt-in (postgresql, benchmark) reutilizado sin ralentizar CI default
- AVIF degradable con `features.check('avif')` y `@requires_avif` en tests
- Helper `_companion_url_for_jpeg` unifica lookup webp/avif

### What Was Inefficient

- git-secrets bloquea commits con ciertas cadenas en artefactos `.planning/`
- Tabla Progress en ROADMAP desincronizada hasta cierre (fases 21–23)
- `gsd-tools audit-open` sigue roto en Node 26

### Patterns Established

- `_init_database()`: `upgrade()` salvo `app.testing` (create_all solo pytest)
- `create_pg_app()` — rebind URI + upgrade + seed para integración PG
- Markers CI opt-in: `postgresql`, `benchmark` excluidos de addopts default
- `OptimizedImageVariants.avif: bytes | None` — tercer formato opcional

### Key Lessons

- Baseline Alembic squashed evita cadena de migraciones huérfanas en brownfield
- Documentar `flask db stamp head` en DEPLOY ahorra incidentes en prod existente
- Entrega picture progresiva (AVIF first) no rompe URLs JPEG almacenadas

## Milestone: v1.7 — SEO & OG Images

**Shipped:** 2026-05-26  
**Phases:** 3 | **Plans:** 3

### What Was Built

- `Config.SITE_URL` + `absolute_url()` como template global para URLs absolutas
- Meta Open Graph y Twitter Card en `post_detail.html` con descripción truncada
- Pipeline `utils/og_image.py`: companion `.og.jpg` 1200×630 en upload y save admin

### What Worked

- Secuencia SITE_URL → meta tags → OG pipeline respetó dependencias de crawlers
- Reutilizar `public_url_to_uploads_relative` y patrón companion de WebP/AVIF
- Fallos OG no bloquean CMS (`og_write_failed`, `og_sync_failed`)

### What Was Inefficient

- `gsd-tools audit-open` y `milestone complete` parcialmente rotos (accomplishments vacíos)
- Tests SEO sensibles a `.og.jpg` residual en `static/uploads/` — nombres únicos necesarios
- Artefactos de planificación fase 26 sin commit hasta el cierre del milestone

### Patterns Established

- `og_url_for_jpeg(relative_path)` — lookup companion solo si fichero existe en disco
- `sync_post_og_image(post)` tras commit en admin new/edit
- `cast(dict[str, Any], current_app.config)` para Pyright strict en helpers SEO/URL

### Key Lessons

- Meta tags requieren URLs absolutas antes de cualquier og:image
- Companion OG sigue política “solo uploads nuevos/editados” sin backfill
- Filtrar `.og.jpg` al contar archivos `.jpg` en tests de upload

## Milestone: v1.8 — SEO Crawlability & Discovery

**Shipped:** 2026-05-26  
**Phases:** 3 | **Plans:** 3

### What Was Built

- Sitemap dinámico `/sitemap.xml` con lastmod y URLs absolutas
- `robots.txt` + canonical en blog, contacto y posts
- Meta OG/Twitter en listado `/blog` (`og:type=website`)

### What Worked

- Reutilizar `absolute_url()` y patrones de fase 27 (sitemap) → 28 (robots) → 29 (meta)
- Módulos `utils/sitemap.py` y `utils/robots.py` simétricos; tests HTTP + unit
- Decisions de discuss-phase 27 evitaron scope creep (sin paginación en sitemap)

### What Was Inefficient

- `gsd-tools audit-open` falla con `ReferenceError: output is not defined`
- Fases 28–29 ejecutadas sin PLAN formal completo (discuss inline + implementación directa)

### Patterns Established

- Bloque `{% block canonical %}` en `base.html` separado de `{% block meta %}`
- Helpers `site_meta_title/description/listing_og_url` para meta de sitio vs post
- `cast(list[Post], query.all())` en utils SEO para Pyright strict

### Key Lessons

- Canonical de paginación debe alinearse con sitemap (ambos apuntan a `/blog` sin query)
- Listing meta usa `og:type=website`; posts mantienen `article`
- Milestone SEO pequeño (3 fases) encaja bien en una sesión continua

## Milestone: v1.9 — SEO Structured Data

**Shipped:** 2026-05-28  
**Phases:** 2 | **Plans:** 2

### What Was Built

- JSON-LD `BlogPosting` en detalle de post con paridad meta OG
- `@graph` WebSite + CollectionPage en listado `/blog` (página 1)
- Bloque `structured_data` reutilizable en `base.html`

### What Worked

- Patrón fase 30 → 31: helper Python + template global + tests HTML
- Discuss-phase 31 acotó @graph vs WebSite solo y paginación
- Reutilización total de `site_meta_*` y `default_og_image_url()`

### What Was Inefficient

- `gsd-tools milestone complete` extrajo accomplishments vacíos ("Plan:")
- Milestone incluyó trabajo Impeccable UI fuera del scope SEO (commits paralelos)

### Patterns Established

- `site_listing_json_ld()` retorna `@context` + `@graph`
- JSON-LD condicional: `{% if posts.page == 1 %}` en blog.html
- Tests negativos: ausencia de ld+json en `/blog?page=2`

### Key Lessons

- Rich results encajan después de crawl basics (v1.7–v1.8) sin rework
- @graph WebSite + CollectionPage aporta semántica sin complejidad excesiva
- Milestone de 2 fases es ideal para cierre en una sesión

## Milestone: v2.0 — UI Pro Max

**Shipped:** 2026-05-29  
**Phases:** 9 | **Plans:** 21

### What Was Built

- Tokens y primitivas CSS admin/auth/public en monolito `app.css`
- Migración completa de templates auth, admin y público sin `style=` inline en scope
- Macros Jinja (`page_header`, `empty_state`, auth-panel)
- Audit WCAG 2.2 AA con `40-VERIFICATION.md`, fixes export/landmarks, `test_a11y_regression.py`

### What Worked

- CSS-only constraint evitó regresiones backend y mantuvo SEO/JSON-LD intactos
- Fases 32→39 en cadena: foundation → auth → admin → public → audit
- Tests de regresión por superficie (auth, admin, public, a11y) en cada fase

### What Was Inefficient

- `gsd-tools milestone complete` generó bullets "Completed:" vacíos en MILESTONES.md
- E2E Playwright no ejecutable en sandbox CI del agente (`playwright install` manual)
- Fase 30 JSON-LD quedó en `.planning/phases/` hasta el cierre (ahora en v1.9-phases)

### Patterns Established

- Secciones CSS por superficie: Admin & Auth, Public, brand tokens
- `admin-export.js` IIFE con `preventDefault` + `aria-describedby` en export bloqueado
- `<footer role="contentinfo">` en `base.html`

### Key Lessons

- Audit a11y al final del milestone captura hallazgos cross-template que fases aisladas no ven
- Impeccible + DESIGN.md como contrato evita drift visual entre admin y público
- 144 unit tests es la nueva baseline post-v2.0

## Cross-Milestone Trends

| Milestone | Phases | Plans | Focus |
|-----------|--------|-------|-------|
| v2.0 | 9 | 21 | UI unificado Impeccible + WCAG audit |
| v1.9 | 2 | 2 | JSON-LD BlogPosting + WebSite graph |
| v1.8 | 3 | 3 | Sitemap + robots/canonical + listing OG meta |
| v1.7 | 3 | 3 | SITE_URL + OG/Twitter meta + OG image pipeline |
| v1.6 | 4 | 4 | Migrate + PG + benchmarks + AVIF |
| v1.5 | 3 | 3 | WebP dual-format + picture delivery |
| v1.3 | 3 | 7 | Playwright E2E + CI |
| v1.0 | 3 | 12 | Type safety + UX + Email |
