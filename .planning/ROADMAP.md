# Roadmap: Flask Blog CMS

## Milestones

- ✅ **v1.0 Type Safety & UX Enhancements** — Phases 1-3 (shipped 2026-05-20) — [archivo](milestones/v1.0-ROADMAP.md)
- ✅ **v1.1 Testing & Quality Foundation** — Phases 4-6 (shipped 2026-05-20) — [archivo](milestones/v1.1-ROADMAP.md)
- ✅ **v1.2 Type Safety Completion** — Phases 7-9 (shipped 2026-05-20) — [archivo](milestones/v1.2-ROADMAP.md)
- ✅ **v1.3 E2E & Browser Confidence** — Phases 10-12 (shipped 2026-05-21) — [archivo](milestones/v1.3-ROADMAP.md)
- ✅ **v1.4 Production Readiness & Observability** — Phases 13-16 (shipped 2026-05-21) — [archivo](milestones/v1.4-ROADMAP.md)
- 🚧 **v1.5 Performance & Media** — Phases 17-19 (active)

## Active Work

**Milestone Goal:** Reducir peso de imágenes y mejorar LCP con WebP auto-generado en uploads y entrega `<picture>` en frontend.

| # | Phase | Goal | Requirements | Status |
|---|-------|------|--------------|--------|
| 17 | Pipeline WebP | 1/1 | Complete    | 2026-05-21 |
| 18 | Upload dual-format | 1/1 | Complete    | 2026-05-21 |
| 19 | Entrega frontend | 1/1 | Complete    | 2026-05-21 |

## Phase Details

### Phase 17: Pipeline WebP

**Goal:** Operadores obtienen bytes JPEG y WebP optimizados desde una sola función reutilizable.

**Depends on:** Phase 16 (v1.4 shipped)

**Requirements:** PERF-01, PERF-01b

**Success Criteria:**

1. `image_helpers` expone API dual-output (JPEG + WebP) con ladder de calidad hasta ≤200KB
2. WebP usa método Pillow estándar; RGB como JPEG (alpha → fondo blanco)
3. Tests unitarios cubren tamaño, formatos y casos PNG/JPEG de entrada
4. Pyright strict sigue en 0 errores; pytest existente en verde

**Plans:** 1/1 plans complete

Plans:
- [x] 17-01-PLAN.md — API dual JPEG+WebP en image_helpers con tests y retrocompat wrapper

### Phase 18: Upload dual-format

**Goal:** Cada imagen subida vía EasyMDE persiste par `.jpg` + `.webp` en `static/uploads/`.

**Depends on:** Phase 17

**Requirements:** PERF-01, PERF-01d

**Success Criteria:**

1. `upload_image` guarda ambos ficheros con mismo UUID base
2. Respuesta JSON a EasyMDE sigue devolviendo URL `.jpg` (compatibilidad Markdown)
3. Helper `webp_url_for_jpeg(path)` devuelve URL WebP si existe companion, else None
4. Tests unitarios del helper y integración upload (mock filesystem)

**Plans:** 1/1 plans complete

Plans:
- [x] 18-01-PLAN.md — Dual persist upload_image + webp_url_for_jpeg + tests

### Phase 19: Entrega frontend

**Goal:** Navegadores compatibles cargan WebP; el resto recibe JPEG sin URLs rotas.

**Depends on:** Phase 18

**Requirements:** PERF-01c, PERF-01d

**Success Criteria:**

1. Macro Jinja `<picture>` reutilizable con source WebP + img JPEG fallback
2. `blog.html` featured images usan macro cuando companion WebP existe
3. Imágenes en contenido Markdown renderizado usan macro (post-proceso o filter)
4. Pyright + pytest + E2E CI en verde; sin regresión visual en smoke E2E

**Plans:** 1/1 plans complete

Plans:
- [x] 19-01-PLAN.md — Macro picture + build_responsive_image_html + rewrite Markdown + tests

## Progress

| Phase | Plans | Completed |
|-------|-------|-----------|
| 17 | 1 | 0/1 |
| 18 | 1 | 0/1 |
| 19 | — | — |

## Milestone Summary (planned)

**Key decisions:**

- Extender Pillow existente — sin flask-imagekit ni CDN
- JPEG fallback obligatorio — URLs históricas y Markdown intactos
- WebP solo en uploads nuevos — sin batch re-process

**Deferred to future:**

- TEST-11 benchmarks, INFRA-01 Migrate, INFRA-02 PostgreSQL, PERF-02 OG images, PERF-03 AVIF

---
*Last updated: 2026-05-21 — v1.5 roadmap created*
