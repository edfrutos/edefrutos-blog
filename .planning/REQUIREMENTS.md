# Requirements: Flask Blog CMS

**Defined:** 2026-05-20
**Milestone:** v1.2 Type Safety Completion
**Core Value:** Código que inspire confianza — type-safe, predecible, fácil de extender

## v1.2 Requirements

### Type Safety (deuda TYPE-06)

- [x] **TYPE-06**: `utils/mail.py` y `utils/wxr.py` pasan `pyright` en modo strict (sin depender del bloque relajado de `utils/` en `executionEnvironments`)
- [x] **TYPE-07**: `utils/rate_limit.py` y `utils/markdown_helpers.py` añadidos a `strict[]`; bloque `executionEnvironments` de `utils/` eliminado
- [x] **TYPE-08**: Módulos `views/auth.py`, `views/admin.py`, `views/main.py`, `views/api.py` pasan `pyright` strict; bloque relajado de `views/` eliminado
- [x] **TYPE-09**: `pyrightconfig.json` sin `executionEnvironments` relajados; `pyright` local y workflow **Type Checking** reportan 0 errores

## v2 Requirements (deferred)

### Testing & E2E

- **TEST-10**: E2E con Playwright (login, publicar post, contacto)
- **TEST-11**: Benchmarks de carga automatizados

### Production & Observability

- **INFRA-01**: Rate limit compartido (Redis) para Gunicorn multi-worker
- **INFRA-03**: structlog
- **INFRA-04**: Sentry
- **PERF-01**: WebP auto-generation

## Out of Scope

| Feature | Reason |
|---------|--------|
| Migración a mypy | Pyright ya integrado en CI |
| Tipar `migrations/` o `test_functional.py` | No en `include` de pyright |
| Refactor funcional de views | Solo tipado; comportamiento HTTP sin cambios |
| E2E Playwright en v1.2 | Diferido; foco cerrar TYPE-06 |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| TYPE-06 | Phase 7 | Complete |
| TYPE-07 | Phase 7 | Complete |
| TYPE-08 | Phase 8 | Complete |
| TYPE-09 | Phase 9 | Complete |

**Coverage:**
- v1.2 requirements: 4 total
- Mapped to phases: 4
- Unmapped: 0 ✓

---
*Requirements defined: 2026-05-20*
*Last updated: 2026-05-20 — milestone v1.2*
