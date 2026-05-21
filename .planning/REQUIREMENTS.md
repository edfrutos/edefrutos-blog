# Requirements: Flask Blog CMS

**Defined:** 2026-05-20
**Milestone:** v1.3 — E2E & Browser Confidence
**Core Value:** Código que inspire confianza — type-safe, predecible, fácil de extender

## v1.3 Requirements

### E2E Infrastructure

- [x] **TEST-10**: Proyecto incluye Playwright + pytest-playwright: dependencias en `requirements.txt`, configuración (`pytest.ini` o `playwright.config`), directorio `tests/e2e/`, y documentación para instalar browsers (`playwright install`) y ejecutar la suite localmente

### E2E Critical Flows

- [x] **TEST-12**: Suite E2E verifica en navegador: (1) login admin con sesión persistente, (2) crear o publicar una entrada desde el panel admin, (3) envío exitoso del formulario de contacto (con CSRF) — usando app en modo testing y datos seed conocidos (`admin123`)

### E2E CI

- [x] **TEST-13**: GitHub Actions ejecuta la suite E2E en headless en cada PR a `main` (job separado o step dedicado), sin desactivar el gate pytest+cobertura ni Pyright; falla el check si algún flujo E2E falla

## Future Requirements

### Performance & Load

- **TEST-11**: Benchmarks de carga automatizados

### Production & Observability

- **INFRA-01**: Rate limit compartido (Redis) para Gunicorn multi-worker
- **INFRA-03**: structlog
- **INFRA-04**: Sentry
- **PERF-01**: WebP auto-generation

## Out of Scope

| Feature | Reason |
|---------|--------|
| E2E multi-navegador (Safari, mobile) | Solo Chromium en v1.3; ampliar después si hace falta |
| E2E contra producción remota | Solo entorno local/CI controlado |
| Visual regression / screenshots baseline | Complejidad; fuera del valor del milestone |
| Sustituir tests de integración HTTP | E2E complementa pytest, no reemplaza |
| TEST-11 benchmarks | Diferido explícitamente |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| TEST-10 | Phase 10 | Complete |
| TEST-12 | Phase 11 | Complete |
| TEST-13 | Phase 12 | Complete |

**Coverage:**
- v1.3 requirements: 3 total
- Mapped to phases: 3
- Unmapped: 0 ✓

---
*Requirements defined: 2026-05-20 — milestone v1.3*
