# Flask Blog CMS

## What This Is

Blog personal con CMS integrado: entradas en Markdown, panel de administración, autenticación con aprobación de usuarios, exportación WordPress, listado con imágenes destacadas, formulario de contacto con CSRF y envío de correo vía Gmail.

## Core Value

Código que inspire confianza — type-safe, predecible, fácil de extender. Si el código es confiable, construir nuevas funcionalidades es placentero en lugar de arriesgado.

## Current Milestone

*(Ninguno activo — v1.2 shipped 2026-05-20. Usar `/gsd-new-milestone`.)*

## Current State (post-v1.2)

- **Type safety:** Pyright strict en `models/`, `config/`, `app.py`, `utils/*`, `views/*`; sin `executionEnvironments`
- **UX:** Imagen destacada, contacto CSRF, email en cola
- **Tests:** 53 tests, 96.9% cov models/utils, CI `tests.yml` + `type-check.yml`

## Requirements

### Validated (v1.0 + v1.1)

- ✓ Type hints, Pyright CI por capas, UX, email, pytest — v1.0–v1.1

### Validated (v1.2)

- ✓ TYPE-06–09 — Pyright strict utils + views; sin `executionEnvironments`; CI 0 errores

### Deferred (backlog)

- TEST-10 — E2E Playwright
- INFRA — Redis rate limit, structlog, Sentry

## Context

**Stack:** Python 3.11, Flask, SQLAlchemy, SQLite, Pyright strict rollout.

**Reference:** `.planning/intel/PYRIGHT-ROLLOUT.md` (olas A/B/C, stubs, comandos).

**Planning:** Milestones v1.0–v1.2 en `.planning/milestones/`.

## Constraints

- **Tech Stack:** Flask + SQLAlchemy — sin migrar de framework
- **Python:** 3.11+
- **CI:** No romper `tests.yml` ni cobertura ≥70% mientras se tipa

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Rollout por capas (v1.0) | CI verde sin bloquear entrega | ✓ Good — TYPE-05 |
| Cerrar TYPE-06 antes de E2E | Tipado estable reduce flakiness futura | ✓ v1.2 |
| Stubs locales `typings/` | Flask/WTF sin tipos upstream | ✓ Mantener y ampliar si hace falta |

## Evolution

Este documento evoluciona en transiciones de fase y límites de milestone.

**Tras cada milestone:** revisar Core Value, Validated/Deferred, y estado en intel (PYRIGHT-ROLLOUT).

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
*Last updated: 2026-05-20 — v1.2 archived*
