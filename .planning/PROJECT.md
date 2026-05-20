# Flask Blog CMS

## What This Is

Blog personal con CMS integrado: entradas en Markdown, panel de administración, autenticación con aprobación de usuarios, exportación WordPress, listado con imágenes destacadas, formulario de contacto con CSRF y envío de correo vía Gmail.

## Core Value

Código que inspire confianza — type-safe, predecible, fácil de extender. Si el código es confiable, construir nuevas funcionalidades es placentero en lugar de arriesgado.

## Current Milestone: v1.1 Testing & Quality Foundation

**Goal:** Base de tests automatizados (pytest + cobertura + CI) sobre el código type-safe de v1.0.

**Target features:**
- Infraestructura pytest (`tests/`, fixtures, conftest)
- Unit tests en models y utils (≥70% cobertura)
- Integration tests HTTP + email mock
- CI con pytest en PRs

## Current State (v1.0 shipped 2026-05-20)

- **Type safety:** Pyright strict, modelos SQLAlchemy 2.0 `Mapped[]`, views con `ResponseReturnValue`, CI con type check
- **UX:** Imagen destacada 40/60, lazy load, uploads ≤200KB, `/contacto` con honeypot y rate limit
- **Email:** Cola en hilo para contacto, reset y notificaciones; `/health` + `/health/email`; Gmail App Password documentado
- **Tests:** 31 tests funcionales pasando

## Requirements

### Validated (v1.0)

- ✓ Type hints en models, utils y views — v1.0 Phase 1
- ✓ Pyright strict + CI — v1.0 Phase 1
- ✓ Imagen destacada y layout listado — v1.0 Phase 2
- ✓ Formulario contacto + CSRF — v1.0 Phase 2
- ✓ Email Gmail, cola async, health check — v1.0 Phase 3
- ✓ Blog, CMS, auth, API, Docker — pre-existente

### Active (v1.1)

- [x] pytest + estructura `tests/` — TEST-01 (fase 4)
- [x] Cobertura ≥70% models/utils — TEST-04–06 (fase 5, 96.9%)
- [ ] Integration tests + CI — TEST-07–09, TEST-03

### Out of Scope

| Feature | Reason |
|---------|--------|
| CAPTCHA | Honeypot + rate limit suficientes |
| Campo separado featured image | Extracción desde Markdown (D-01) |
| OAuth login | Email/password suficiente para blog personal |
| Migración PostgreSQL | SQLite OK hasta escalar |

## Context

**Stack:** Python 3.11, Flask, SQLAlchemy, SQLite, Flask-Mail, Flask-WTF, EasyMDE, Docker + Gunicorn.

**Deployment:** Plesk + MariaDB documentado en `DEPLOY.md`.

**Planning:** Milestone v1.0 archivado en `.planning/milestones/`. Siguiente: `/gsd-new-milestone`.

## Constraints

- **Tech Stack:** Flask + SQLAlchemy — sin migrar de framework
- **Database:** SQLite dev; PostgreSQL solo si escala
- **Python:** 3.11+
- **Editor:** EasyMDE — mantener

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Type hints antes que testing | Base sólida para tests | ✓ Good — Phase 1 |
| Pyright strict | Máxima detección de errores | ✓ Good — CI activo |
| Imagen desde Markdown | Sin campo extra en CMS | ✓ Good — Phase 2 |
| Gmail App Password | SMTP simple sin servidor propio | ✓ Good — contacto + reset OK |
| CSRF Flask-WTF global | ASVS L1 | ✓ Good — hidden inputs corregidos |
| Rate limit en memoria | Simplicidad v1 | ⚠️ Revisit — no comparte entre workers Gunicorn |
| Email en hilo daemon | No bloquear HTTP | ✓ Good — Phase 3 |

## Evolution

Tras v1.0: prioridad testing antes de nuevas features (decisión original del proyecto).

---
*Last updated: 2026-05-20 — milestone v1.1 started*
