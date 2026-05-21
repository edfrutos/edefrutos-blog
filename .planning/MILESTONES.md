# Milestones

## v1.2 Type Safety Completion (Shipped: 2026-05-20)

**Phases:** 3 (7–9) | **Requirements:** TYPE-06–09

**Goal:** Pyright strict en `views/` y `utils/` sin `executionEnvironments` relajados; CI 0 errores.

**Delivered:** Olas A–C; `strict[]` completo; `pyright` 0 errores; workflows Tests + Type Checking en verde.

**Archives:**

- [Roadmap](milestones/v1.2-ROADMAP.md) · [Requirements](milestones/v1.2-REQUIREMENTS.md)
- [Phase artifacts](milestones/v1.2-phases/) — 07, 08, 09
- [Pyright rollout](intel/PYRIGHT-ROLLOUT.md)

---

## v1.1 Testing & Quality Foundation (Shipped: 2026-05-20)

**Phases:** 3 (4–6) | **Plans:** 8 | **Commits:** 17 (v1.0..HEAD)

**Delivered:** Infraestructura pytest, 53 tests (unit + integration), cobertura 96.9% en models/utils, CI pytest en PRs paralelo a Pyright.

**Key accomplishments:**

- `pytest.ini`, `tests/conftest.py`, batería funcional migrada (31 checks, TEST-02)
- Tests unitarios User/Post y utils (markdown, image, rate_limit) con gate ≥70%
- Integración CSRF/login, contacto con mock mail, health con config explícita
- `.github/workflows/tests.yml` — `pytest tests/ --cov-fail-under=70` en cada PR

**Archives:**

- [Roadmap](milestones/v1.1-ROADMAP.md)
- [Requirements](milestones/v1.1-REQUIREMENTS.md)
- [Phase artifacts](milestones/v1.1-phases/) — 04-infraestructura-pytest, 05-cobertura-unitaria, 06-integracion-y-ci

### Known Gaps

- *(ninguno crítico; TYPE-06 cerrado en v1.2)*

---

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
- [Phase artifacts](milestones/v1.0-phases/) — 01-type-hints-foundation, 02-ux-features

---
