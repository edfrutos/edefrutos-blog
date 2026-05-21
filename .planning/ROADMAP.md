# Roadmap: Flask Blog CMS

## Milestones

- ✅ **v1.0 Type Safety & UX Enhancements** — Phases 1-3 (shipped 2026-05-20) — [archivo](milestones/v1.0-ROADMAP.md)
- ✅ **v1.1 Testing & Quality Foundation** — Phases 4-6 (shipped 2026-05-20) — [archivo](milestones/v1.1-ROADMAP.md)
- ✅ **v1.2 Type Safety Completion** — Phases 7-9 (shipped 2026-05-20) — [archivo](milestones/v1.2-ROADMAP.md)
- ✅ **v1.3 E2E & Browser Confidence** — Phases 10-12 (shipped 2026-05-21) — [archivo](milestones/v1.3-ROADMAP.md)
- 🚧 **v1.4 Production Readiness & Observability** — Phases 13-16 (active)

## Active Work

**Milestone Goal:** Preparar la app para producción con logs estructurados, monitorización de errores, rate limiting fiable multi-worker y hardening de seguridad.

| # | Phase | Goal | Requirements | Status |
|---|-------|------|--------------|--------|
| 13 | Logging estructurado | structlog unificado con request_id en toda la app | INFRA-03 | Complete |
| 14 | Monitorización Sentry | Errores capturados opt-in vía SENTRY_DSN | INFRA-04 | Complete |
| 15 | Rate limit Redis | Límite compartido entre workers con fallback in-memory | INFRA-05 | Complete |
| 16 | Hardening seguridad | Validación URL next en login + prueba regresión | SEC-01 | Complete |

## Phase Details

### Phase 13: Logging estructurado

**Goal:** Operadores pueden diagnosticar incidencias con logs JSON parseables que incluyen request_id y contexto consistente.

**Depends on:** Phase 12 (v1.3 shipped)

**Requirements:** INFRA-03, INFRA-03b

**Success Criteria:**

1. Views y utils usan `structlog.get_logger()` (no `current_app.logger` ni `print` en app runtime)
2. JSON en prod (`FLASK_ENV=production`), console renderer en dev
3. `request_id` presente en cada línea de log HTTP
4. Pyright strict sigue en 0 errores; pytest existente en verde

**Plans:** 2/2 complete

- [x] 13-01 — setup_logging + RequestID + prod/dev renderer
- [x] 13-02 — migrar admin/mail + log handler 500

### Phase 14: Monitorización Sentry

**Goal:** Errores de producción visibles en Sentry cuando el operador configura `SENTRY_DSN`.

**Depends on:** Phase 13

**Requirements:** INFRA-04, INFRA-04b

**Success Criteria:**

1. `sentry-sdk[flask]` en requirements; init condicional si `SENTRY_DSN` presente
2. Excepciones 500 y errores no capturados llegan a Sentry con release/environment
3. Sin DSN: cero overhead, app arranca normal
4. Documentado en `.env.example` y README sección deploy

**Plans:** 2/2 complete

- [x] 14-01 — sentry-sdk + init_sentry opt-in
- [x] 14-02 — capture 500 + context + docs

### Phase 15: Rate limit Redis

**Goal:** El formulario de contacto respeta el límite 3/h por IP de forma consistente con múltiples workers Gunicorn.

**Depends on:** Phase 14

**Requirements:** INFRA-05, INFRA-05b, INFRA-05c

**Success Criteria:**

1. Backend Redis cuando `REDIS_URL` configurado; in-memory cuando ausente
2. Misma API de decorador `@rate_limited` — sin cambios en views
3. Tests unitarios cubren ambos backends
4. Test de integración confirma límite compartido con Redis (mock o fakeredis)

**Plans:** 2/2 complete

- [x] 15-01 — backends memory/Redis + init opt-in
- [x] 15-02 — tests fakeredis + docs + conftest

### Phase 16: Hardening seguridad

**Goal:** Login no redirige a URLs externas; prueba de regresión cubierta.

**Depends on:** Phase 15

**Requirements:** SEC-01, SEC-01b

**Success Criteria:**

1. `next=` externo ignorado; redirect a `main.blog` o ruta interna válida
2. Prueba HTTP: login con `next` externo → redirect interno
3. Pyright + pytest + E2E CI en verde

**Plans:** 2/2 complete

- [x] 16-01 — url_safe helper + login view + template
- [x] 16-02 — unit + integración HTTP SEC-01b

## Progress

| Phase | Plans | Completed |
|-------|-------|-----------|
| 13 | — | — |
| 14 | — | — |
| 15 | — | — |
| 16 | — | — |

## Milestone Summary (planned)

**Key decisions:**

- Redis y Sentry opt-in vía env — dev local sin dependencias extra
- structlog antes de Sentry — logs estructurados enriquecen contexto Sentry
- Rate limit Redis antes de hardening — contacto es superficie pública crítica
- PERF-01 WebP diferido — no bloquea prod readiness

**Deferred to future:**

- PERF-01 WebP, TEST-11 benchmarks, INFRA-01 Migrate, INFRA-02 PostgreSQL

---
*Last updated: 2026-05-21 — Phase 16 complete (milestone v1.4 phases done)*
