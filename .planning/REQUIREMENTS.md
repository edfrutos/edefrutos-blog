# Requirements: Flask Blog CMS

**Defined:** 2026-05-20
**Milestone:** *(pendiente — usar `/gsd-new-milestone`)*
**Core Value:** Código que inspire confianza — type-safe, predecible, fácil de extender

## Backlog (candidatos próximo milestone)

Requisitos diferidos de v1.2. Priorizar en `/gsd-new-milestone`.

### Testing & E2E

- **TEST-10**: E2E con Playwright (login, publicar post, contacto)
- **TEST-11**: Benchmarks de carga automatizados

### Production & Observability

- **INFRA-01**: Rate limit compartido (Redis) para Gunicorn multi-worker
- **INFRA-03**: structlog
- **INFRA-04**: Sentry
- **PERF-01**: WebP auto-generation

## Out of Scope (heredado)

| Feature | Reason |
|---------|--------|
| Migración a mypy | Pyright ya integrado en CI |
| Tipar `migrations/` o `test_functional.py` | No en `include` de pyright |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| — | — | — |

*Sin milestone activo. Archivos v1.0–v1.2: `.planning/milestones/v*-REQUIREMENTS.md`*

---
*Fresh requirements file after v1.2 archive — 2026-05-20*
