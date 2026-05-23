# Flask Blog CMS

## What This Is

Blog personal con CMS integrado: entradas en Markdown, panel de administración, autenticación con aprobación de usuarios, exportación WordPress, listado con imágenes destacadas, formulario de contacto con CSRF y envío de correo vía Gmail. Imágenes optimizadas en JPEG+WebP con entrega progresiva vía `<picture>`. La calidad se valida con pytest (unit + integración), Pyright strict y Playwright E2E en CI.

## Core Value

Código que inspire confianza — type-safe, predecible, fácil de extender. Si el código es confiable, construir nuevas funcionalidades es placentero en lugar de arriesgado.

## Current Milestone: v1.6 Production Scale & Media Evolution

**Goal:** Preparar escalado de base de datos (migraciones + PostgreSQL), medir impacto real del pipeline WebP con benchmarks, y extender el pipeline de imágenes con AVIF.

**Target features:**

- Flask-Migrate como camino principal de schema (`upgrade` vs `create_all`)
- PostgreSQL validado en tests y documentado para producción
- Benchmarks reproducibles de rutas críticas post-WebP
- Variante AVIF en upload y entrega `<picture>` progresiva

## Current State (post-v1.5)

- **Type safety:** Pyright strict en todo el código aplicación; CI Type Checking 0 errores
- **Tests:** 56+ pytest unit + integration + 4 E2E Chromium
- **CI:** Tres workflows en paralelo — `tests.yml`, `type-check.yml`, `e2e.yml`
- **Observabilidad:** structlog JSON en prod, Sentry opt-in, Redis rate limit opt-in
- **Seguridad:** Login `next=` validado (`utils/url_safe.py`)
- **Imágenes:** Pipeline dual JPEG+WebP en upload; entrega `<picture>` en listado y Markdown
- **DB:** Flask-Migrate instalado con `migrations/` parcial; `app.py` aún usa `db.create_all()`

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

### Validated (v1.5)

- ✓ PERF-01 — Pipeline upload dual JPEG+WebP end-to-end (Phases 17–18)
- ✓ PERF-01b — Variantes ≤200KB en capa helper (Phase 17)
- ✓ PERF-01c — `<picture>` WebP + fallback JPEG en listado y Markdown (Phase 19)
- ✓ PERF-01d — Helper companion URL consumido en entrega (Phases 18–19)

### Active (v1.6)

- [ ] INFRA-01 — Migrate como camino principal de schema
- [ ] INFRA-01b — Migraciones versionadas cubren modelos actuales
- [x] INFRA-02 — PostgreSQL validado en integración
- [x] INFRA-02b — Guía deploy PostgreSQL actualizada
- [ ] TEST-11 — Benchmarks reproducibles rutas críticas
- [ ] TEST-11b — Baseline documentado post-WebP
- [ ] PERF-03 — Variante AVIF en pipeline upload
- [ ] PERF-03b — Entrega `<picture>` con source AVIF

### Deferred (backlog)

- PERF-02 — OG image auto-generation

## Context

**Stack:** Python 3.11, Flask, SQLAlchemy, SQLite/PostgreSQL, Pyright strict, pytest, Playwright, Pillow.

**Imágenes:** Upload dual-format + entrega `<picture>` en blog y Markdown (v1.5). AVIF como siguiente formato.

**DB:** `DATABASE_URL` ya normaliza `postgres://` → `postgresql://`; falta validar PG en CI y migrar off `create_all()`.

**Testing:** `pytest.ini` excluye `e2e` por defecto; E2E con `-o addopts="-ra" -m e2e tests/e2e/`.

**Planning:** Milestones v1.0–v1.5 en `.planning/milestones/`.

## Constraints

- **Tech Stack:** Flask + SQLAlchemy — sin migrar de framework
- **Python:** 3.11+
- **CI:** Mantener tres jobs; nuevos checks como jobs paralelos si aplica
- **SQLite dev:** Sigue siendo default local; PostgreSQL opt-in vía env
- **Pillow:** Extender pipeline existente; AVIF solo si codec disponible
- **Compatibilidad:** JPEG fallback obligatorio; AVIF/WebP son mejoras progresivas

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Rollout por capas (v1.0) | CI verde sin bloquear entrega | ✓ Good |
| E2E tras pytest estable (v1.3) | HTTP cubre lógica; browser valida UX | ✓ Good |
| Redis/Sentry opt-in (v1.4) | Dev local sin dependencias extra | ✓ Good |
| Pillow dual-output (v1.5) | Reutilizar `image_helpers`; sin nueva dependencia | ✓ Good |
| JPEG fallback obligatorio (v1.5) | Compatibilidad navegadores antiguos y URLs existentes | ✓ Good |
| WebP solo uploads nuevos (v1.5) | Sin batch re-process; entrega progresiva | ✓ Good |
| Migrate antes de PG (v1.6) | Schema versionado antes de cambiar motor | Pending |
| AVIF opcional/degradable (v1.6) | No todos los entornos Pillow tienen AVIF | Pending |

## Evolution

**Tras cada milestone:** revisar Core Value, Validated/Deferred, y estado en intel.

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
*Last updated: 2026-05-22 — v1.6 milestone started*
