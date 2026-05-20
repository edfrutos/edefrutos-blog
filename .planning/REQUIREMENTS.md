# Requirements: Flask Blog CMS

**Defined:** 2026-05-20
**Milestone:** v1.1 Testing & Quality Foundation
**Core Value:** Código que inspire confianza — type-safe, predecible, fácil de extender

## v1.1 Requirements

### Test Infrastructure

- [x] **TEST-01**: Proyecto usa pytest con `tests/` (unit + integration), `conftest.py` y fixtures reutilizables
- [x] **TEST-02**: Suite funcional existente migrada o integrada sin perder cobertura actual (31 checks)
- [x] **TEST-03**: CI ejecuta pytest en cada PR (GitHub Actions)

### Unit Coverage

- [x] **TEST-04**: Models (`User`, `Post`) con tests de métodos críticos (password, tokens, `featured_image_url`, `to_dict`)
- [x] **TEST-05**: Utils (`markdown_helpers`, `image_helpers`, `rate_limit`) con tests unitarios aislados
- [x] **TEST-06**: Cobertura global ≥70% en `models/` y `utils/` (reporte `coverage.py`)

### Integration Tests

- [x] **TEST-07**: Flujos HTTP con `app.test_client()`: login, CSRF en POST, contacto (mock mail)
- [x] **TEST-08**: Email: mock SMTP o `mail.capture` — verificar enqueue sin envío real
- [x] **TEST-09**: Health endpoints (`/health`, `/health/email`) con configuración válida e inválida

## Type Safety debt (v1.0 carry-over → v1.1+)

Cumplido en CI (TYPE-05), pendiente de endurecimiento estricto en capas web:

- [ ] **TYPE-06**: `views/` y `utils/mail.py`, `utils/wxr.py` pasan Pyright **sin** reglas relajadas en `executionEnvironments` (ver `.planning/intel/PYRIGHT-ROLLOUT.md`)

**Olas sugeridas:** utils (Ola A) → views (Ola B) → quitar relajaciones en `pyrightconfig.json` (Ola C).

## v2 Requirements (deferred)

### E2E & Performance

- **TEST-10**: E2E con Playwright (login, publicar post, contacto)
- **TEST-11**: Benchmarks de carga automatizados
- **PERF-01**: WebP auto-generation
- **INFRA-03**: structlog
- **INFRA-04**: Sentry

## Out of Scope

| Feature | Reason |
|---------|--------|
| E2E Playwright en v1.1 | Alcance amplio; pytest + integration primero |
| 100% coverage | 70% en capas críticas es suficiente para blog personal |
| Tests de UI visual | Sin framework de screenshot en este milestone |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| TEST-01 | Phase 4 | Complete |
| TEST-02 | Phase 4 | Complete |
| TEST-03 | Phase 6 | Complete |
| TEST-04 | Phase 5 | Complete |
| TEST-05 | Phase 5 | Complete |
| TEST-06 | Phase 5 | Complete |
| TEST-07 | Phase 6 | Complete |
| TEST-08 | Phase 6 | Complete |
| TEST-09 | Phase 6 | Complete |
| TYPE-06 | Phase 5–6 (o decimal) | Pending |

**Coverage:**
- v1.1 requirements: 10 total (9 TEST + 1 TYPE debt)
- Mapped to phases: 10
- Unmapped: 0 ✓

---
*Requirements defined: 2026-05-20*
*Last updated: 2026-05-20 — TYPE-06 Pyright rollout documentado*
