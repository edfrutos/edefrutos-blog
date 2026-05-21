# Flask Blog CMS

## What This Is

Blog personal con CMS integrado: entradas en Markdown, panel de administración, autenticación con aprobación de usuarios, exportación WordPress, listado con imágenes destacadas, formulario de contacto con CSRF y envío de correo vía Gmail. La calidad se valida con pytest (unit + integración), Pyright strict y Playwright E2E en CI.

## Core Value

Código que inspire confianza — type-safe, predecible, fácil de extender. Si el código es confiable, construir nuevas funcionalidades es placentero en lugar de arriesgado.

## Current Milestone: v1.4 Production Readiness & Observability

**Goal:** Preparar la app para producción con logs estructurados, monitorización de errores, rate limiting fiable multi-worker y hardening de seguridad.

**Target features:**
- structlog unificado en toda la aplicación (reemplazar `current_app.logger` / `print` en runtime)
- Sentry opt-in vía `SENTRY_DSN`
- Rate limit con Redis en prod, fallback local sin Redis
- Validación de URL `next` en login + prueba de regresión

## Current State (post-v1.3)

- **Type safety:** Pyright strict en todo el código aplicación; CI Type Checking 0 errores
- **Tests:** 56 pytest (unit + integration, cobertura ≥70%) + 4 E2E Chromium
- **CI:** Tres workflows en paralelo — `tests.yml`, `type-check.yml`, `e2e.yml`
- **E2E:** Login admin, publicar post, contacto, smoke home; servidor efímero en `tests/e2e/`
- **Gaps prod:** Redirect externo en `next=` (`views/auth.py`, fase 16)

## Requirements

### Validated (v1.0 + v1.1)

- ✓ Type hints, Pyright CI por capas, UX, email, pytest — v1.0–v1.1

### Validated (v1.2)

- ✓ TYPE-06–09 — Pyright strict utils + views; sin `executionEnvironments`

### Validated (v1.3)

- ✓ TEST-10 — Infraestructura Playwright (`tests/e2e/`, marcador `e2e`)
- ✓ TEST-12 — Flujos E2E críticos (login, post, contacto)
- ✓ TEST-13 — CI E2E headless en PRs

### Active (v1.4)

- SEC-01 — Validación de redirect post-login (solo rutas internas)

### Validated (v1.4)

- ✓ INFRA-03 — Structured logging con structlog en toda la app
- ✓ INFRA-03b — Logs JSON en production, console en dev
- ✓ INFRA-04 — Sentry opt-in vía `SENTRY_DSN`
- ✓ INFRA-04b — Errores 500 y contexto request_id/user id en Sentry
- ✓ INFRA-05 — Redis rate limit opt-in vía `REDIS_URL`
- ✓ INFRA-05b — Fallback in-memory sin Redis
- ✓ INFRA-05c — Límite compartido multi-worker con Redis

### Deferred (backlog)

- TEST-11 — Benchmarks de carga
- PERF-01 — WebP auto-generation
- INFRA-01 — Flask-Migrate
- INFRA-02 — PostgreSQL

## Context

**Stack:** Python 3.11, Flask, SQLAlchemy, SQLite, Pyright strict, pytest, Playwright.

**Testing:** `pytest.ini` excluye `e2e` por defecto; E2E con `-o addopts="-ra" -m e2e tests/e2e/`.

**Planning:** Milestones v1.0–v1.3 en `.planning/milestones/`.

## Constraints

- **Tech Stack:** Flask + SQLAlchemy — sin migrar de framework
- **Python:** 3.11+
- **CI:** Mantener tres jobs; nuevos checks como jobs paralelos si aplica
- **Puerto dev:** 5003 (E2E usa servidor efímero, no 5003)
- **Redis:** Opt-in vía env; entorno local sin Redis obligatorio

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Rollout por capas (v1.0) | CI verde sin bloquear entrega | ✓ Good |
| Cerrar TYPE-06 antes de E2E | Tipado estable reduce flakiness | ✓ v1.2 |
| E2E tras pytest estable (v1.3) | HTTP cubre lógica; browser valida UX | ✓ Good — 4 E2E en CI |
| Servidor efímero E2E | Evita conflicto con dev :5003 | ✓ Mantener |
| Job `e2e.yml` separado | No sustituye cobertura ni Pyright | ✓ Mantener |
| Redis opt-in (v1.4) | Dev local sin dependencias extra | ✓ Good |
| Sentry opt-in (v1.4) | Sin DSN = sin overhead | ✓ Good |

## Evolution

**Tras cada milestone:** revisar Core Value, Validated/Deferred, y estado en intel.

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
*Last updated: 2026-05-21 — Phase 15 complete*
