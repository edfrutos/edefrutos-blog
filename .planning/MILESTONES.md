# Milestones

## v1.0 Type Safety & UX Enhancements (Shipped: 2026-05-20)

**Phases:** 3 | **Plans:** 12 | **Commits:** ~78 (17–20 May 2026)

**Delivered:** Base type-safe con Pyright strict, listado blog con imágenes destacadas, formulario de contacto seguro, y sistema de email Gmail con cola en background y health checks.

**Key accomplishments:**

- SQLAlchemy 2.0 `Mapped[]` en modelos + Pyright strict con CI
- Views tipadas con `ResponseReturnValue` (auth, admin, main, api)
- CSRF global Flask-WTF + formulario `/contacto` con honeypot y rate limit
- `featured_image_url` desde Markdown + layout 40/60 + uploads JPEG ≤200KB
- Cola email unificada, `/health/email`, documentación Gmail App Password

**Archives:**

- [Roadmap](milestones/v1.0-ROADMAP.md)
- [Requirements](milestones/v1.0-REQUIREMENTS.md)

**Note:** Sin milestone audit previo (`/gsd-audit-milestone` recomendado para v1.1).

---
