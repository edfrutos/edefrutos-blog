# Flask Blog CMS

## What This Is

Blog personal con CMS integrado: entradas en Markdown, panel de administración, autenticación con aprobación de usuarios, exportación WordPress, listado con imágenes destacadas, formulario de contacto con CSRF y envío de correo vía Gmail.

## Core Value

Código que inspire confianza — type-safe, predecible, fácil de extender. Si el código es confiable, construir nuevas funcionalidades es placentero en lugar de arriesgado.

## Current Milestone: v1.3 E2E & Browser Confidence

**Goal:** Validar flujos críticos del blog en navegador real con Playwright, complementando pytest HTTP.

**Target features:**
- Infraestructura Playwright + pytest-playwright en el repo
- E2E: login admin, crear/publicar post, formulario de contacto
- Integración en CI (headless) sin romper gates existentes (pytest + Pyright)

## Current State (post-v1.2)

- **Type safety:** Pyright strict en `models/`, `config/`, `utils/*`, `views/*`; sin `executionEnvironments`
- **UX:** Imagen destacada, contacto CSRF, email en cola, URLs de medios sin 404 fantasma
- **Tests:** 56+ tests pytest, cobertura ≥70%, CI `tests.yml` + `type-check.yml`
- **E2E:** Pendiente — solo integración HTTP con `test_client`

## Requirements

### Validated (v1.0 + v1.1)

- ✓ Type hints, Pyright CI por capas, UX, email, pytest — v1.0–v1.1

### Validated (v1.2)

- ✓ TYPE-06–09 — Pyright strict utils + views; sin `executionEnvironments`; CI 0 errores

### Active (v1.3)

- TEST-10 — Infraestructura Playwright
- TEST-12 — Flujos E2E críticos (login, post, contacto)
- TEST-13 — CI E2E headless

### Deferred (backlog)

- TEST-11 — Benchmarks de carga
- INFRA — Redis rate limit, structlog, Sentry
- PERF-01 — WebP auto-generation

## Context

**Stack:** Python 3.11, Flask, SQLAlchemy, SQLite, Pyright strict, pytest.

**Testing:** `tests/` con unit + integration; CSRF on en `tests/integration/conftest.py`; admin seed `admin123` en `TestingConfig`.

**Reference:** `.planning/milestones/v1.1-phases/` (pytest patterns), `README.md` (puerto dev 5003).

**Planning:** Milestones v1.0–v1.2 en `.planning/milestones/`.

## Constraints

- **Tech Stack:** Flask + SQLAlchemy — sin migrar de framework
- **Python:** 3.11+
- **CI:** No romper `tests.yml` ni `type-check.yml`; E2E como job complementario
- **Puerto dev:** 5003 (`PORT` / `FLASK_RUN_PORT` en `.env`)

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Rollout por capas (v1.0) | CI verde sin bloquear entrega | ✓ Good — TYPE-05 |
| Cerrar TYPE-06 antes de E2E | Tipado estable reduce flakiness futura | ✓ v1.2 |
| Stubs locales `typings/` | Flask/WTF sin tipos upstream | ✓ Mantener |
| E2E tras pytest estable (v1.3) | Base HTTP ya cubre lógica; browser valida UX real | Pending |

## Evolution

Este documento evoluciona en transiciones de fase y límites de milestone.

**Tras cada milestone:** revisar Core Value, Validated/Deferred, y estado en intel.

<details>
<summary>v1.2 milestone (archived)</summary>

TYPE-06–09, Olas A–C. Ver `milestones/v1.2-ROADMAP.md` y `v1.2-phases/`.

</details>

<details>
<summary>v1.1 milestone (archived)</summary>

pytest, 53 tests, cobertura 96.9%, CI tests. Ver `milestones/v1.1-ROADMAP.md`.

</details>

<details>
<summary>v1.0 milestone (archived)</summary>

Type hints, UX, email. Ver `milestones/v1.0-ROADMAP.md`.

</details>

---
*Last updated: 2026-05-20 — v1.3 E2E milestone started*
