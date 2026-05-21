# Roadmap: Flask Blog CMS

## Milestones

- ✅ **v1.0 Type Safety & UX Enhancements** — Phases 1-3 (shipped 2026-05-20) — [archivo](milestones/v1.0-ROADMAP.md)
- ✅ **v1.1 Testing & Quality Foundation** — Phases 4-6 (shipped 2026-05-20) — [archivo](milestones/v1.1-ROADMAP.md)
- ✅ **v1.2 Type Safety Completion** — Phases 7-9 (shipped 2026-05-20) — [archivo](milestones/v1.2-ROADMAP.md)
- ✅ **v1.3 E2E & Browser Confidence** — Phases 10-12 (shipped 2026-05-21)

## Milestone Goal (v1.3)

Validar en navegador real los flujos que más importan al usuario (admin, contenido, contacto) y ejecutarlos en CI, sin regresionar pytest ni Pyright.

## Phases

| # | Phase | Goal | Requirements | Status |
|---|-------|------|--------------|--------|
| 10 | Infraestructura Playwright | Playwright instalable y ejecutable en el repo | TEST-10 | Complete |
| 11 | Flujos E2E críticos | Login, post y contacto pasan en browser | TEST-12 | Complete |
| 12 | E2E en CI | GitHub Actions corre E2E headless en PRs | TEST-13 | Complete |

## Phase Details

### Phase 10: Infraestructura Playwright

**Goal:** Desarrolladores pueden instalar browsers y ejecutar una suite E2E vacía o smoke que arranca la app de prueba.

**Depends on:** Phase 9 (v1.2 shipped)

**Requirements:** TEST-10

**Success Criteria** (what must be TRUE):

1. `playwright` y `pytest-playwright` están en `requirements.txt` con versiones fijadas
2. Existe `tests/e2e/` con `conftest.py` que levanta o apunta a la app (`create_app('testing')` o `base_url` documentado en puerto fijo)
3. Instalación de Chromium documentada en README; comando local para la suite bajo `tests/e2e/` descubre al menos un smoke que abre la home
4. La suite E2E no interfiere con la batería unitaria/integración (marcador `e2e` o directorio separado)

**Plans:** 2 plans

Plans:
- [x] 10-01-PLAN.md — deps Playwright, pytest.ini e2e, tests/e2e/conftest live server (TEST-10)
- [x] 10-02-PLAN.md — smoke home/blog + README E2E (TEST-10)

---

### Phase 11: Flujos E2E críticos

**Goal:** Los tres journeys del backlog (login admin, publicar post, contacto) están automatizados y estables localmente.

**Depends on:** Phase 10

**Requirements:** TEST-12

**Success Criteria** (what must be TRUE):

1. Test E2E: admin inicia sesión con credenciales seed y accede al panel sin error
2. Test E2E: admin crea o publica una entrada y el título aparece en el listado público o en admin
3. Test E2E: visitante envía formulario de contacto con CSRF válido y ve confirmación (mail mockeado o sin SMTP real)
4. Flujos usan selectores resilientes (roles/labels); reintentos mínimos documentados si hay timing

**Plans:** 3 plans

Plans:
- [x] 11-01-PLAN.md — conftest CSRF + helpers + login E2E (TEST-12)
- [x] 11-02-PLAN.md — publicar post + README flujos (TEST-12)
- [x] 11-03-PLAN.md — contacto CSRF + mock mail (TEST-12)

---

### Phase 12: E2E en CI

**Goal:** Cada PR a `main` ejecuta E2E headless además de pytest y Pyright.

**Depends on:** Phase 11

**Requirements:** TEST-13

**Success Criteria** (what must be TRUE):

1. Workflow GitHub Actions instala dependencias Python, browsers Playwright y ejecuta la suite E2E headless
2. Job E2E es paralelo a `tests.yml` y `type-check.yml` (no sustituye cobertura unitaria)
3. PR falla si E2E falla; README indica cómo reproducir localmente
4. Tiempo de job razonable (<10 min) o documentada limitación si se acota scope

**Plans:** 2 plans

Plans:
- [x] 12-01-PLAN.md — workflow e2e.yml (TEST-13)
- [x] 12-02-PLAN.md — README CI + trazabilidad (TEST-13)

## Progress

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 10. Infraestructura Playwright | 2/2 | Complete | 2026-05-20 |
| 11. Flujos E2E críticos | 3/3 | Complete | 2026-05-21 |
| 12. E2E en CI | 2/2 | Complete | 2026-05-21 |

## Shipped Phases (resumen)

<details>
<summary>✅ v1.0 – v1.2 (Phases 1–9) — SHIPPED</summary>

| Milestone | Phases | Archivo |
|-----------|--------|---------|
| v1.0 | 1–3 | [v1.0-ROADMAP](milestones/v1.0-ROADMAP.md) · [artifacts](milestones/v1.0-phases/) |
| v1.1 | 4–6 | [v1.1-ROADMAP](milestones/v1.1-ROADMAP.md) · [artifacts](milestones/v1.1-phases/) |
| v1.2 | 7–9 | [v1.2-ROADMAP](milestones/v1.2-ROADMAP.md) · [artifacts](milestones/v1.2-phases/) |

</details>

---
*Last updated: 2026-05-20 — v1.3 roadmap created*
