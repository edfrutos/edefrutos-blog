# Flask Blog CMS

## What This Is

Blog personal con CMS integrado: entradas en Markdown, panel de administración, autenticación con aprobación de usuarios, exportación WordPress, listado con imágenes destacadas, formulario de contacto con CSRF y envío de correo vía Gmail. La calidad se valida con pytest (unit + integración), Pyright strict y Playwright E2E en CI.

## Core Value

Código que inspire confianza — type-safe, predecible, fácil de extender. Si el código es confiable, construir nuevas funcionalidades es placentero en lugar de arriesgado.

## Current Milestone: v1.5 Performance & Media

**Goal:** Reducir peso de imágenes y mejorar LCP generando WebP automáticamente en uploads y sirviéndolo con fallback JPEG en el frontend.

**Target features:**
- Pipeline Pillow que produce JPEG + WebP ≤200KB en `utils/image_helpers.py`
- Upload admin guarda par `.jpg` + `.webp` por imagen optimizada
- Templates usan `<picture>` con source WebP y fallback JPEG (listado y contenido)

## Current State (post-v1.4, phase 17)

- **Type safety:** Pyright strict en todo el código aplicación; CI Type Checking 0 errores
- **Tests:** 65 pytest (unit + integration) + 4 E2E Chromium
- **CI:** Tres workflows en paralelo — `tests.yml`, `type-check.yml`, `e2e.yml`
- **Observabilidad:** structlog JSON en prod, Sentry opt-in, Redis rate limit opt-in
- **Seguridad:** Login `next=` validado (`utils/url_safe.py`)
- **Imágenes:** `image_helpers` expone API dual JPEG+WebP; upload admin aún solo persiste JPEG (fase 18)

## Requirements

### Validated (v1.0 + v1.1)

- ✓ Type hints, Pyright CI por capas, UX, email, pytest — v1.0–v1.1

### Validated (v1.2)

- ✓ TYPE-06–09 — Pyright strict utils + views; sin `executionEnvironments`

### Validated (v1.3)

- ✓ TEST-10 — Infraestructura Playwright (`tests/e2e/`, marcador `e2e`)
- ✓ TEST-12 — Flujos E2E críticos (login, post, contacto)
- ✓ TEST-13 — CI E2E headless en PRs

### Validated (v1.4)

- ✓ INFRA-03 — Structured logging con structlog en toda la app
- ✓ INFRA-03b — Logs JSON en production, console en dev
- ✓ INFRA-04 — Sentry opt-in vía `SENTRY_DSN`
- ✓ INFRA-04b — Errores 500 y contexto request_id/user id en Sentry
- ✓ INFRA-05 — Redis rate limit opt-in vía `REDIS_URL`
- ✓ INFRA-05b — Fallback in-memory sin Redis
- ✓ INFRA-05c — Límite compartido multi-worker con Redis
- ✓ SEC-01 — Redirect post-login solo rutas internas
- ✓ SEC-01b — Regresión HTTP redirect malicioso

### Validated (v1.5 — partial)

- ✓ PERF-01b — Variantes JPEG y WebP ≤200KB en capa helper (Phase 17)
- ◐ PERF-01 — API dual WebP en `image_helpers`; persistencia upload pendiente (Phase 18)

### Active (v1.5)

- PERF-01 — Completar pipeline upload (persistir `.webp` en admin)
- PERF-01c — `<picture>` con source WebP y fallback JPEG en templates
- PERF-01d — Helper URL companion `.webp` desde ruta `.jpg`

### Deferred (backlog)

- TEST-11 — Benchmarks de carga
- INFRA-01 — Flask-Migrate
- INFRA-02 — PostgreSQL
- PERF-02 — OG image auto-generation
- PERF-03 — AVIF variants

## Context

**Stack:** Python 3.11, Flask, SQLAlchemy, SQLite, Pyright strict, pytest, Playwright, Pillow.

**Imágenes:** `utils/image_helpers.py` produce JPEG+WebP vía `optimize_image_variants_for_upload`; upload admin aún JPEG-only hasta fase 18.

**Testing:** `pytest.ini` excluye `e2e` por defecto; E2E con `-o addopts="-ra" -m e2e tests/e2e/`.

**Planning:** Milestones v1.0–v1.4 en `.planning/milestones/`.

## Constraints

- **Tech Stack:** Flask + SQLAlchemy — sin migrar de framework
- **Python:** 3.11+
- **CI:** Mantener tres jobs; nuevos checks como jobs paralelos si aplica
- **Puerto dev:** 5003 (E2E usa servidor efímero, no 5003)
- **Pillow:** Extender pipeline existente; no introducir flask-imagekit
- **Compatibilidad:** URLs `.jpg` existentes siguen válidas; WebP es mejora progresiva

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Rollout por capas (v1.0) | CI verde sin bloquear entrega | ✓ Good |
| E2E tras pytest estable (v1.3) | HTTP cubre lógica; browser valida UX | ✓ Good |
| Redis/Sentry opt-in (v1.4) | Dev local sin dependencias extra | ✓ Good |
| Pillow dual-output (v1.5) | Reutilizar `image_helpers`; sin nueva dependencia | ✓ Phase 17 helper |
| JPEG fallback obligatorio (v1.5) | Compatibilidad navegadores antiguos y URLs existentes | Pending |

## Evolution

**Tras cada milestone:** revisar Core Value, Validated/Deferred, y estado en intel.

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
*Last updated: 2026-05-21 — Phase 17 complete*
