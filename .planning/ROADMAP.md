# Roadmap: Flask Blog CMS

## Milestones

- ✅ **v1.0 Type Safety & UX Enhancements** — Phases 1-3 (shipped 2026-05-20) — [archivo](milestones/v1.0-ROADMAP.md)
- ✅ **v1.1 Testing & Quality Foundation** — Phases 4-6 (shipped 2026-05-20) — [archivo](milestones/v1.1-ROADMAP.md)
- ✅ **v1.2 Type Safety Completion** — Phases 7-9 (shipped 2026-05-20) — TYPE-06 cerrado

## Phases

<details>
<summary>✅ v1.0 + v1.1 (Phases 1-6) — SHIPPED</summary>

Ver `.planning/milestones/v1.0-ROADMAP.md` y `v1.1-ROADMAP.md`.

</details>

### ✅ v1.2 Type Safety Completion (Shipped 2026-05-20)

**Milestone Goal:** Pyright strict en `views/` y `utils/` sin relajaciones; CI Type Checking a 0 errores.

- [x] **Phase 7: Utils strict (Ola A)** — mail, wxr y utilidades restantes (3 planes) — completed 2026-05-20
- [x] **Phase 8: Views strict (Ola B)** — auth, admin, main, api — completed 2026-05-20
- [x] **Phase 9: Config y verificación CI (Ola C)** — quitar executionEnvironments y validar — completed 2026-05-20

## Phase Details

### Phase 7: Utils strict (Ola A)
**Goal**: Utilidades críticas tipadas en strict sin bloque relajado en `pyrightconfig.json`
**Depends on**: v1.1 shipped (CI tests + pyright por capas)
**Requirements**: TYPE-06, TYPE-07
**Success Criteria** (what must be TRUE):
  1. `pyright utils/mail.py` y `pyright utils/wxr.py` reportan 0 errores con reglas strict
  2. `utils/rate_limit.py` y `utils/markdown_helpers.py` están en `strict[]` y pasan análisis
  3. El bloque `executionEnvironments` para `utils/` está eliminado de `pyrightconfig.json`
  4. Workflow **Type Checking** sigue en verde (sin regresión en capas ya strict)
**Plans:** 3 plans

Plans:
- [x] 07-01-PLAN.md — Quick wins: rate_limit + markdown_helpers en strict[] (TYPE-07)
- [x] 07-02-PLAN.md — Pyright strict utils/mail.py (TYPE-06)
- [x] 07-03-PLAN.md — Pyright strict wxr.py + quitar executionEnvironment utils (TYPE-06, TYPE-07)

**Reference:** `.planning/intel/PYRIGHT-ROLLOUT.md` — Ola A

### Phase 8: Views strict (Ola B)
**Goal**: Toda la capa HTTP (`views/`) cumple Pyright strict
**Depends on**: Phase 7
**Requirements**: TYPE-08
**Success Criteria** (what must be TRUE):
  1. `pyright views/` reporta 0 errores con reglas strict (sin executionEnvironment relajado)
  2. Formularios WTForms, uploads y respuestas JSON tienen tipos explícitos o narrowing verificable
  3. Stubs en `typings/` ampliados solo si Pyright lo exige (Flask/WTF/FileStorage)
  4. Suite pytest (`tests/`) sigue pasando con gate de cobertura ≥70%
**Plans:** 4 plans (ejecutados 2026-05-20)

Plans:
- [x] 08-01 — api.py + main.py + stub flask_wtf
- [x] 08-02 — admin.py (cast User, helpers config)
- [x] 08-03 — auth.py (cast queries y current_user)
- [x] 08-04 — strict[] views + eliminar executionEnvironments views

**Reference:** `.planning/intel/PYRIGHT-ROLLOUT.md` — Ola B

### Phase 9: Config y verificación CI (Ola C)
**Goal**: Configuración Pyright unificada y deuda TYPE-06 cerrada en documentación
**Depends on**: Phase 8
**Requirements**: TYPE-09
**Success Criteria** (what must be TRUE):
  1. `pyrightconfig.json` no contiene `executionEnvironments` con diagnósticos relajados
  2. `pyright` en raíz del proyecto → 0 errors, 0 warnings
  3. Push a `main` deja workflow **Type Checking** en success sin cambios de umbral
  4. `.planning/intel/PYRIGHT-ROLLOUT.md` y REQUIREMENTS marcan TYPE-06–09 como completados
**Plans:** 1 plan (verificación, 2026-05-20)

Plans:
- [x] 09-VERIFICATION.md — pyright 0 errors, CI verde, PYRIGHT-ROLLOUT + TYPE-09

**Reference:** `.planning/intel/PYRIGHT-ROLLOUT.md` — Ola C

## Progress

| Phase | Milestone | Plans | Status | Completed |
|-------|-----------|-------|--------|-----------|
| 1–6 | v1.0–v1.1 | — | Complete | 2026-05-20 |
| 7. Utils strict | v1.2 | 3/3 | Complete | 2026-05-20 |
| 8. Views strict | v1.2 | 4/4 | Complete | 2026-05-20 |
| 9. Config y CI | v1.2 | 1/1 | Complete | 2026-05-20 |

---
*Last updated: 2026-05-20 — milestone v1.2 roadmap created*
