# Flask Blog CMS

## What This Is

Blog personal con CMS integrado: entradas en Markdown, panel de administración, autenticación con aprobación de usuarios, exportación WordPress, listado con imágenes destacadas, formulario de contacto con CSRF y envío de correo vía Gmail.

## Core Value

Código que inspire confianza — type-safe, predecible, fácil de extender. Si el código es confiable, construir nuevas funcionalidades es placentero en lugar de arriesgado.

## Current State (v1.1 shipped 2026-05-20)

- **Type safety:** Pyright strict en `models/`; CI type-check en verde; `views/` con reglas relajadas (TYPE-06 pendiente)
- **UX:** Imagen destacada 40/60, lazy load, uploads ≤200KB, `/contacto` con honeypot y rate limit
- **Email:** Cola en hilo, `/health` + `/health/email`, Gmail App Password documentado
- **Tests:** 53 tests pytest (40 unit + 13 integration focalizados + batería funcional); cobertura **96.9%** en models/utils; CI `tests.yml` + `type-check.yml` en PRs

## Next Milestone Goals

Sin milestone activo. Candidatos para v1.2+:

- TYPE-06: Pyright strict en `views/` y utils mail/wxr
- TEST-10: E2E Playwright
- Rate limit compartido (Redis) para multi-worker Gunicorn

Iniciar planning: `/gsd-new-milestone`

<details>
<summary>v1.1 milestone context (archived)</summary>

**Goal:** Base de tests automatizados (pytest + cobertura + CI) sobre el código type-safe de v1.0.

**Shipped:** TEST-01–09 completos; TYPE-06 diferido.

</details>

<details>
<summary>v1.0 milestone context (archived)</summary>

**Shipped 2026-05-20:** Type hints, UX (imágenes + contacto), email system.

Ver `.planning/milestones/v1.0-ROADMAP.md`.

</details>

## Requirements

### Validated (v1.0 + v1.1)

- ✓ Type hints, Pyright CI, UX, email — v1.0
- ✓ pytest, cobertura ≥70%, integración HTTP, CI tests — v1.1

### Deferred

- TYPE-06 — Pyright strict capas web (ver PYRIGHT-ROLLOUT.md)
- TEST-10+ — E2E Playwright (v2)

## Context

**Stack:** Python 3.11, Flask, SQLAlchemy, SQLite, Flask-Mail, Flask-WTF, EasyMDE, Docker + Gunicorn.

**Deployment:** Plesk + MariaDB documentado en `DEPLOY.md`.

**Planning:** Milestones v1.0 y v1.1 archivados en `.planning/milestones/`.

## Constraints

- **Tech Stack:** Flask + SQLAlchemy — sin migrar de framework
- **Database:** SQLite dev; PostgreSQL solo si escala
- **Python:** 3.11+
- **Editor:** EasyMDE — mantener

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Type hints antes que testing | Base sólida para tests | ✓ Good — v1.0 |
| Pyright strict en models primero | CI verde sin bloquear views | ✓ Good — rollout gradual |
| CSRF dual en tests | No romper batería funcional | ✓ Good — v1.1 |
| Mock mail en integración | CI sin secrets SMTP | ✓ Good — v1.1 |
| Rate limit en memoria | Simplicidad | ⚠️ Revisit — multi-worker |

---
*Last updated: 2026-05-20 — v1.1 milestone shipped*
