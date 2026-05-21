# Requirements: Flask Blog CMS

**Defined:** 2026-05-21
**Milestone:** v1.5 — Performance & Media
**Core Value:** Código que inspire confianza — type-safe, predecible, fácil de extender

## v1.5 Requirements

### Image Optimization (PERF)

- [x] **PERF-01**: Pipeline de upload genera variante WebP automáticamente junto al JPEG
- [x] **PERF-01b**: Ambas variantes respetan presupuesto ≤200KB (misma política que JPEG actual)
- [ ] **PERF-01c**: Templates sirven WebP vía `<picture>` con `<source type="image/webp">` y fallback `<img>` JPEG
- [x] **PERF-01d**: Helper resuelve URL companion `.webp` desde ruta `.jpg` cuando el fichero existe

## Future Requirements

Deferred a milestone futuro.

| ID | Requirement | Reason deferred |
|----|-------------|-----------------|
| TEST-11 | Benchmarks de carga | Baseline posible tras medir impacto WebP |
| INFRA-01 | Flask-Migrate | Schema estable; no urgente |
| INFRA-02 | PostgreSQL | SQLite suficiente para escala actual |
| PERF-02 | OG image auto-generation | Alta complejidad; diferenciador no table stakes |
| PERF-03 | Variantes AVIF | WebP primero; AVIF como iteración futura |

## Out of Scope

| Feature | Reason |
|---------|--------|
| flask-imagekit | Pipeline Pillow existente suficiente |
| CDN / image proxy | Despliegue actual sirve estáticos directamente |
| Re-procesar uploads históricos | Solo imágenes nuevas; migración batch diferida |
| AVIF en v1.5 | Scope acotado a WebP + JPEG |
| CAPTCHA | Anti-feature documentado en v1.0 |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| PERF-01, PERF-01b | Phase 17 | Pending |
| PERF-01 (upload), PERF-01d | Phase 18 | Pending |
| PERF-01c, PERF-01d | Phase 19 | Pending |

**Coverage:** 4/4 requirement IDs mapped ✓
