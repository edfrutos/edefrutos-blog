# Requirements: Flask Blog CMS

**Defined:** 2026-05-22
**Milestone:** v1.6 — Production Scale & Media Evolution
**Core Value:** Código que inspire confianza — type-safe, predecible, fácil de extender

## v1.6 Requirements

### Database Infrastructure (INFRA)

- [x] **INFRA-01**: Arranque de app usa `flask db upgrade` como camino principal de schema (no `db.create_all()` en producción)
- [x] **INFRA-01b**: Migraciones en `migrations/versions/` cubren modelos actuales (User, Post) y son aplicables desde cero
- [x] **INFRA-02**: Suite de integración pasa contra PostgreSQL además de SQLite (service container CI o marcador opt-in local)
- [x] **INFRA-02b**: `DEPLOY.md` documenta `DATABASE_URL` PostgreSQL y pasos de migración SQLite→PostgreSQL

### Performance Measurement (TEST)

- [x] **TEST-11**: Benchmarks reproducibles (pytest-benchmark o script dedicado) para rutas críticas: home, listado blog, post individual
- [x] **TEST-11b**: Baseline documentado en `.planning/intel/` con métricas antes/después WebP en al menos una ruta con imágenes

### Image Optimization (PERF)

- [x] **PERF-03**: Pipeline `image_helpers` genera variante AVIF junto a JPEG+WebP cuando el codec está disponible en Pillow
- [x] **PERF-03b**: Entrega `<picture>` incluye `<source type="image/avif">` cuando companion AVIF existe; fallback JPEG intacto

## Future Requirements

Deferred a milestone futuro.

| ID | Requirement | Reason deferred |
|----|-------------|-----------------|
| PERF-02 | OG image auto-generation | Alta complejidad; diferenciador SEO, no bloqueante para escala DB |

## Out of Scope

| Feature | Reason |
|---------|--------|
| Re-procesar uploads históricos a AVIF | Misma política que v1.5: solo imágenes nuevas |
| Migración automática SQLite→PG en runtime | Operación manual/documentada; no magic en app |
| CDN / image proxy | Despliegue actual sirve estáticos directamente |
| Cambio de ORM o framework | Constraint de proyecto |
| CAPTCHA | Anti-feature documentado en v1.0 |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| INFRA-01, INFRA-01b | Phase 20 | Complete |
| INFRA-02, INFRA-02b | Phase 21 | Complete |
| TEST-11, TEST-11b | Phase 22 | Complete |
| PERF-03, PERF-03b | Phase 23 | Complete |

**Coverage:** 8/8 requirement IDs mapped ✓

---
*Requirements defined: 2026-05-22*
*Last updated: 2026-05-22 after roadmap creation*
