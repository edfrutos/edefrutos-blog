# Roadmap: Flask Blog CMS

## Milestones

- ✅ **v1.0 Type Safety & UX Enhancements** — Phases 1-3 (shipped 2026-05-20) — [archivo](milestones/v1.0-ROADMAP.md)
- ✅ **v1.1 Testing & Quality Foundation** — Phases 4-6 (shipped 2026-05-20) — [archivo](milestones/v1.1-ROADMAP.md)
- ✅ **v1.2 Type Safety Completion** — Phases 7-9 (shipped 2026-05-20) — [archivo](milestones/v1.2-ROADMAP.md)
- ✅ **v1.3 E2E & Browser Confidence** — Phases 10-12 (shipped 2026-05-21) — [archivo](milestones/v1.3-ROADMAP.md)
- ✅ **v1.4 Production Readiness & Observability** — Phases 13-16 (shipped 2026-05-21) — [archivo](milestones/v1.4-ROADMAP.md)
- ✅ **v1.5 Performance & Media** — Phases 17-19 (shipped 2026-05-22) — [archivo](milestones/v1.5-ROADMAP.md)
- 🚧 **v1.6 Production Scale & Media Evolution** — Phases 20-23 (active)

## Active Work

**Milestone Goal:** Escalar base de datos con migraciones versionadas y PostgreSQL, medir impacto WebP con benchmarks, y extender pipeline de imágenes con AVIF.

| # | Phase | Goal | Requirements | Status |
|---|-------|------|--------------|--------|
| 20 | Migrate production path | Schema vía `flask db upgrade` | INFRA-01, INFRA-01b | Complete |
| 21 | PostgreSQL readiness | PG validado en CI/docs | INFRA-02, INFRA-02b | Complete |
| 22 | Load benchmarks | Baseline reproducible post-WebP | TEST-11, TEST-11b | Complete |
| 23 | AVIF pipeline | Tercer formato + entrega picture | PERF-03, PERF-03b | Planned |

## Phase Details

### Phase 20: Migrate production path

**Goal:** El schema de producción se gestiona con migraciones Alembic versionadas, no con `create_all()` implícito.

**Depends on:** Phase 19 (v1.5 shipped)

**Requirements:** INFRA-01, INFRA-01b

**Success Criteria:**

1. `app.py` (o factory) invoca `flask db upgrade` en arranque prod/dev documentado, o script de deploy lo ejecuta explícitamente
2. Migración(es) cubren tablas/columnas actuales de User y Post (incl. `featured_image_url`)
3. Tests de integración siguen pasando con SQLite `:memory:` tras el cambio
4. README/DEPLOY documentan flujo `flask db migrate` / `flask db upgrade`

**Plans:** 1/1 plans complete

Plans:
- [x] 20-01-PLAN.md — Baseline migration squashed + _init_database upgrade + docs + tests

### Phase 21: PostgreSQL readiness

**Goal:** La app funciona en PostgreSQL en producción con la misma suite de tests que en SQLite.

**Depends on:** Phase 20

**Requirements:** INFRA-02, INFRA-02b

**Success Criteria:**

1. Tests de integración marcados `postgresql` (o job CI paralelo) pasan contra PG 16
2. `TestingConfig` o fixture permite URI PostgreSQL vía env sin romper default SQLite
3. `DEPLOY.md` incluye ejemplo `DATABASE_URL=postgresql://...` y notas Plesk/MariaDB→PG si aplica
4. Pyright strict y pytest unitarios sin regresión en SQLite

**Plans:** 1/1 plans complete

Plans:
- [x] 21-01-PLAN.md — psycopg + factory PG + tests marcados + CI postgresql.yml + docs

### Phase 22: Load benchmarks

**Goal:** Métricas reproducibles demuestran el impacto del pipeline WebP en rutas con imágenes.

**Depends on:** Phase 19 (v1.5 — entrega WebP activa)

**Requirements:** TEST-11, TEST-11b

**Success Criteria:**

1. Benchmarks ejecutables localmente y en CI (modo smoke o job opcional) para `/`, `/blog`, post con featured image
2. Salida incluye latencia p50/p95 o tiempo medio por request (pytest-benchmark o equivalente)
3. Documento en `.planning/intel/` con baseline y comparativa JPEG vs WebP delivery
4. No degrada tiempo de CI por defecto (benchmarks opt-in o threshold laxo)

**Plans:** 1/1 plans complete

Plans:
- [x] 22-01-PLAN.md — pytest-benchmark + seed + delivery compare + intel + CI smoke

### Phase 23: AVIF pipeline

**Goal:** Navegadores compatibles reciben AVIF; el resto mantiene WebP/JPEG sin URLs rotas.

**Depends on:** Phase 18–19 (pipeline dual + picture delivery)

**Requirements:** PERF-03, PERF-03b

**Success Criteria:**

1. `optimize_image_variants_for_upload` escribe `{uuid}.avif` cuando codec disponible; degradación graceful si no
2. Upload admin persiste AVIF companion junto a `.jpg`/`.webp`
3. `build_responsive_image_html` y macro Jinja emiten source AVIF + WebP + img JPEG
4. Tests unitarios cubren generación, helper companion y markup; Pyright 0 errores

**Plans:** 0/1 plans (planned, ready to execute)

Plans:
- [ ] 23-01-PLAN.md — AVIF encode + upload persist + picture markup + unit suite

## Progress

| Phase | Milestone | Plans Complete | Status | Completed |
|-------|-----------|----------------|--------|-----------|
| 20. Migrate production path | v1.6 | 1/1 | Complete | 2026-05-22 |
| 21. PostgreSQL readiness | v1.6 | 0/1 | Not started | — |
| 22. Load benchmarks | v1.6 | 0/1 | Not started | — |
| 23. AVIF pipeline | v1.6 | 0/1 | Not started | — |

## Milestone Summary (planned)

**Key decisions:**

- Migrate antes de PostgreSQL — schema versionado primero
- PostgreSQL opt-in en CI — no obligar PG en dev local
- Benchmarks opt-in — no bloquear PRs con mediciones lentas
- AVIF degradable — skip silencioso si Pillow sin codec AVIF

**Deferred to future:**

- PERF-02 OG image auto-generation

---
*Last updated: 2026-05-22 — v1.6 roadmap created*
