# Roadmap: Flask Blog CMS

## Milestones

- ✅ **v1.0 Type Safety & UX Enhancements** — Phases 1-3 (shipped 2026-05-20) — [archivo](milestones/v1.0-ROADMAP.md)
- ✅ **v1.1 Testing & Quality Foundation** — Phases 4-6 (shipped 2026-05-20) — [archivo](milestones/v1.1-ROADMAP.md)
- ✅ **v1.2 Type Safety Completion** — Phases 7-9 (shipped 2026-05-20) — [archivo](milestones/v1.2-ROADMAP.md)
- ✅ **v1.3 E2E & Browser Confidence** — Phases 10-12 (shipped 2026-05-21) — [archivo](milestones/v1.3-ROADMAP.md)
- ✅ **v1.4 Production Readiness & Observability** — Phases 13-16 (shipped 2026-05-21) — [archivo](milestones/v1.4-ROADMAP.md)
- ✅ **v1.5 Performance & Media** — Phases 17-19 (shipped 2026-05-22) — [archivo](milestones/v1.5-ROADMAP.md)

## Active Work

_No hay milestone activo. Usar `/gsd-new-milestone` para planificar v1.6._

## Phases

<details>
<summary>✅ v1.5 Performance & Media (Phases 17-19) — SHIPPED 2026-05-22</summary>

| # | Phase | Goal | Status | Completed |
|---|-------|------|--------|-----------|
| 17 | Pipeline WebP | API dual JPEG+WebP en image_helpers | Complete | 2026-05-21 |
| 18 | Upload dual-format | Persistir `.jpg` + `.webp` en upload admin | Complete | 2026-05-21 |
| 19 | Entrega frontend | `<picture>` en listado y Markdown | Complete | 2026-05-21 |

**Key decisions:** Pillow dual-output; JPEG fallback obligatorio; WebP solo en uploads nuevos.

**Deferred:** TEST-11 benchmarks, INFRA-01 Migrate, INFRA-02 PostgreSQL, PERF-02 OG images, PERF-03 AVIF.

Ver [milestones/v1.5-ROADMAP.md](milestones/v1.5-ROADMAP.md) para detalle completo.

</details>

## Progress

| Phase | Milestone | Plans Complete | Status | Completed |
|-------|-----------|----------------|--------|-----------|
| 17. Pipeline WebP | v1.5 | 1/1 | Complete | 2026-05-21 |
| 18. Upload dual-format | v1.5 | 1/1 | Complete | 2026-05-21 |
| 19. Entrega frontend | v1.5 | 1/1 | Complete | 2026-05-22 |

---
*Last updated: 2026-05-22 — v1.5 milestone archived*
