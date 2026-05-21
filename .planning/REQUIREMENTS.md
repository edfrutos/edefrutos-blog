# Requirements: Flask Blog CMS

**Defined:** 2026-05-21
**Milestone:** v1.4 — Production Readiness & Observability
**Core Value:** Código que inspire confianza — type-safe, predecible, fácil de extender

## v1.4 Requirements

### Structured Logging (INFRA-03)

- [x] **INFRA-03**: Toda la aplicación usa structlog con `request_id` en contexto (sin `print` en runtime de app)
- [x] **INFRA-03b**: Logs JSON en producción y renderer legible en desarrollo

### Error Monitoring (INFRA-04)

- [x] **INFRA-04**: Integración Sentry opt-in vía `SENTRY_DSN` en `.env`
- [x] **INFRA-04b**: Excepciones no capturadas y errores 500 reportados con contexto Flask

### Distributed Rate Limiting (INFRA-05)

- [x] **INFRA-05**: Rate limit de contacto respaldado por Redis cuando `REDIS_URL` está configurado
- [x] **INFRA-05b**: Fallback local in-memory sin Redis (comportamiento actual preservado)
- [x] **INFRA-05c**: Límite compartido entre workers Gunicorn en producción con Redis

### Security Hardening (SEC)

- [x] **SEC-01**: Redirect post-login solo permite rutas internas (validación de `next=`)
- [x] **SEC-01b**: Prueba de regresión HTTP para redirect malicioso

## Future Requirements

Deferred a milestone futuro.

| ID | Requirement | Reason deferred |
|----|-------------|-----------------|
| PERF-01 | WebP auto-generation | Stretch goal post-INFRA; no bloquea prod |
| TEST-11 | Benchmarks de carga | Mejor tras observabilidad (Sentry + logs) |
| INFRA-01 | Flask-Migrate | Schema estable; no urgente |
| INFRA-02 | PostgreSQL | SQLite suficiente para escala actual |

## Out of Scope

| Feature | Reason |
|---------|--------|
| Redis obligatorio en dev | Aumenta fricción local; opt-in en prod |
| Sentry sin DSN | Sin overhead cuando no configurado |
| PERF-01 en v1.4 | Milestone enfocado en prod readiness |
| E2E multi-navegador | Ya cubierto en v1.3 backlog |
| CAPTCHA | Anti-feature documentado en v1.0 |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| INFRA-03, INFRA-03b | Phase 13 | Complete |
| INFRA-04, INFRA-04b | Phase 14 | Complete |
| INFRA-05, INFRA-05b, INFRA-05c | Phase 15 | Complete |
| SEC-01, SEC-01b | Phase 16 | Complete |

**Coverage:** 4/4 requirement groups mapped ✓
