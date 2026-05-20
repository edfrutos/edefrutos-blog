# Roadmap: Flask Blog CMS

## Milestones

- ✅ **v1.0 Type Safety & UX Enhancements** — Phases 1-3 (shipped 2026-05-20) — [archivo](milestones/v1.0-ROADMAP.md)
- 🚧 **v1.1 Testing & Quality Foundation** — Phases 4-6 (in progress) — pytest, cobertura ≥70%, CI en PRs

## Phases

<details>
<summary>✅ v1.0 Type Safety & UX Enhancements (Phases 1-3) — SHIPPED 2026-05-20</summary>

- [x] **Phase 1: Type Hints Foundation** (7/7 plans) — completed 2026-05-20
- [x] **Phase 2: UX Features** (5/5 plans) — completed 2026-05-20
- [x] **Phase 3: Email System** — completed 2026-05-20

Ver detalles completos en `.planning/milestones/v1.0-ROADMAP.md`.

</details>

### 🚧 v1.1 Testing & Quality Foundation (In Progress)

**Milestone Goal:** Base de tests automatizados (pytest + cobertura + CI) sobre el código type-safe de v1.0.

- [x] **Phase 4: Infraestructura pytest** — pytest, `tests/`, fixtures y migración de suite funcional — completed 2026-05-20
- [x] **Phase 5: Cobertura unitaria** — tests en models/utils con ≥70% cobertura — completed 2026-05-20
- [ ] **Phase 6: Integración y CI** — flujos HTTP, email mock y GitHub Actions en PRs

## Phase Details

### Phase 4: Infraestructura pytest
**Goal**: Desarrolladores pueden ejecutar una suite de tests con pytest de forma estándar y reproducible
**Depends on**: Phase 3 (v1.0 shipped)
**Requirements**: TEST-01, TEST-02
**Success Criteria** (what must be TRUE):
  1. Desarrollador ejecuta `pytest` desde la raíz y ve tests organizados en `tests/` (unit + integration)
  2. Fixtures reutilizables (`app`, `client`, usuario admin) disponibles vía `conftest.py` sin duplicar setup
  3. Los 31 checks de la suite funcional existente pasan como parte de pytest (migrados o integrados sin pérdida)
  4. `pytest`, `pytest-cov` y dependencias están declaradas en `requirements.txt`
**Plans:** 2 plans

Plans:
- [ ] 04-01-PLAN.md — Infraestructura pytest: deps, pytest.ini, conftest, fix _seed_admin (TEST-01)
- [ ] 04-02-PLAN.md — Migrar batería funcional 31 checks + wrapper + README (TEST-02)

**Nota (tipado):** CI Pyright está en verde con strict en `models/`; `views/` y parte de `utils/` usan reglas relajadas hasta TYPE-06. Ver `.planning/intel/PYRIGHT-ROLLOUT.md`.

### Phase 5: Cobertura unitaria
**Goal**: Los métodos críticos de models y utils tienen tests unitarios con cobertura verificable
**Depends on**: Phase 4
**Requirements**: TEST-04, TEST-05, TEST-06
**Success Criteria** (what must be TRUE):
  1. `User` y `Post` tienen tests que verifican hashing de password, tokens de reset, `featured_image_url` y `to_dict`
  2. `markdown_helpers`, `image_helpers` y `rate_limit` tienen tests unitarios aislados sin cliente HTTP
  3. Reporte de `coverage.py` muestra ≥70% de cobertura en `models/` y `utils/`
  4. Desarrollador puede ejecutar `pytest --cov=models --cov=utils` y ver el umbral cumplido
  5. *(Opcional TYPE-06 Ola A)* `utils/mail.py` y `utils/wxr.py` endurecidos en Pyright (sin `executionEnvironments` relajado)
**Plans:** 3 plans

Plans:
- [x] 05-01-PLAN.md — Fixtures unit function-scoped + tests models User/Post (TEST-04)
- [x] 05-02-PLAN.md — Tests unitarios utils: markdown, image, rate_limit (TEST-05)
- [x] 05-03-PLAN.md — .coveragerc + gate ≥70% documentado en README (TEST-06)

### Phase 6: Integración y CI
**Goal**: Flujos HTTP y email se validan automáticamente en cada PR
**Depends on**: Phase 5
**Requirements**: TEST-03, TEST-07, TEST-08, TEST-09
**Success Criteria** (what must be TRUE):
  1. Tests de integración cubren login, protección CSRF en POST y formulario de contacto con mail mockeado
  2. Tests verifican que el email se encola sin envío SMTP real (mock o `mail.capture`)
  3. `/health` y `/health/email` responden correctamente con configuración válida e inválida
  4. GitHub Actions ejecuta pytest en cada PR y falla el check si alguna comprobación falla
  5. *(Opcional TYPE-06 Ola B–C)* `views/` en strict Pyright; workflow Type Checking sin relajaciones por carpeta
**Plans:** 3 plans

Plans:
- [ ] 06-01-PLAN.md — conftest CSRF + tests login/CSRF (TEST-07)
- [ ] 06-02-PLAN.md — contacto mock mail + health endpoints (TEST-08, TEST-09)
- [ ] 06-03-PLAN.md — GitHub Actions pytest + cov gate (TEST-03)

## Progress

| Phase | Milestone | Plans | Status | Completed |
|-------|-----------|-------|--------|-----------|
| 1. Type Hints Foundation | v1.0 | 7/7 | Complete | 2026-05-20 |
| 2. UX Features | v1.0 | 5/5 | Complete | 2026-05-20 |
| 3. Email System | v1.0 | — | Complete | 2026-05-20 |
| 4. Infraestructura pytest | v1.1 | 2/2 | Complete | 2026-05-20 |
| 5. Cobertura unitaria | v1.1 | 3/3 | Complete | 2026-05-20 |
| 6. Integración y CI | v1.1 | 0/3 | Not started | - |

---
*Last updated: 2026-05-20 — Pyright rollout gradual documentado (intel/PYRIGHT-ROLLOUT.md)*
