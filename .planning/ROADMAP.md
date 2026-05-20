# Roadmap: Flask Blog CMS

**Milestone:** v1.0 - Type Safety & UX Enhancements
**Granularity:** Coarse
**Created:** 2026-05-20

## Phases

- [ ] **Phase 1: Type Hints Foundation** - Establish type-safe codebase with SQLAlchemy 2.0 annotations
- [x] **Phase 2: UX Features** - Featured images in listings + contact form with CSRF protection
- [x] **Phase 3: Email System** - Gmail configuration and email queuing for contact/password reset

## Phase Details

### Phase 1: Type Hints Foundation
**Goal**: Establish type-safe codebase that prevents runtime type errors
**Depends on**: Nothing (first phase)
**Requirements**: TYPE-01, TYPE-02, TYPE-03, TYPE-04, TYPE-05
**Success Criteria** (what must be TRUE):
  1. Developer can run `pyright --strict` with zero warnings
  2. CI pipeline blocks merges with type checking errors
  3. SQLAlchemy models surface type errors at development time (not runtime)
  4. View functions catch incorrect return types before deployment
**Plans**: 7 plans in 3 waves (6 executed + 1 gap closure pending)

Plans:
- [x] 01-01-PLAN.md — Tipar User y Post models con SQLAlchemy 2.0 Mapped[] (Wave 1)
- [x] 01-02-PLAN.md — Tipar utilities (mail, wxr, logging) con type hints completos (Wave 1)
- [x] 01-03-PLAN.md — Tipar views simples (main, api) con ResponseReturnValue (Wave 2)
- [x] 01-04-PLAN.md — Tipar views complejas (auth, admin) con ResponseReturnValue (Wave 2)
- [x] 01-05-PLAN.md — Configurar Pyright strict + CI enforcement (Wave 3)
- [x] 01-06-PLAN.md — Gap closure: Pyright venv config + datetime deprecation (Wave 1)
- [x] 01-07-PLAN.md — Gap closure: Type hints syntax (any→Any) + forward refs + views verification (Wave 1)

### Phase 2: UX Features
**Goal**: Blog displays featured images in listings and provides contact form with CSRF protection
**Depends on**: Phase 1
**Requirements**: IMG-01, IMG-02, IMG-03, IMG-04, IMG-05, CONT-01, CONT-02, CONT-03, CONT-04, CONT-05, CONT-06
**Success Criteria** (what must be TRUE):
  1. User sees featured image (first from content) in blog listing with image left (40%), text right (60%)
  2. User experiences fast image loading with lazy loading and <200KB optimization
  3. User sees appropriate fallback when post has no images
  4. User can fill contact form with 3-4 fields and receive confirmation
  5. User cannot submit form from external sites (CSRF protection active)
  6. Contact form validates email format and blocks spam with honeypot + rate limiting
**Plans**: 5 plans in 3 waves
**UI hint**: yes

Plans:
- [x] 02-01-PLAN.md — Flask-WTF CSRF global, tokens en formularios POST y EasyMDE upload (Wave 1)
- [x] 02-02-PLAN.md — Post `featured_image_url` + helper Markdown + migración IMG-01 (Wave 1)
- [x] 02-03-PLAN.md — Listado blog layout UI-SPEC 40/60, lazy, placeholder (Wave 2)
- [x] 02-04-PLAN.md — Optimización Pillow uploads ≤200KB IMG-04 (Wave 2)
- [x] 02-05-PLAN.md — Formulario `/contacto`, rate limit, mail async, navbar, 429 (Wave 3)

### Phase 3: Email System
**Goal**: Reliable email delivery for contact messages and password recovery
**Depends on**: Phase 2
**Requirements**: EMAIL-01, EMAIL-02, EMAIL-03, EMAIL-04, EMAIL-05, EMAIL-06
**Success Criteria** (what must be TRUE):
  1. Admin receives contact form emails in Gmail inbox
  2. User can recover forgotten password via email link
  3. User experiences immediate form submission (email queued, doesn't block request)
  4. Admin can verify email system health via dedicated endpoint
  5. Email errors are logged properly (no silent failures)
  6. Gmail App Password is properly configured in .env with clear documentation
**Plans**: Implementado en sesión (cola unificada, health/email, documentación)

## Progress

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Type Hints Foundation | 6/7 | Gap closure plan added | - |
| 2. UX Features | 5/5 | Complete | 2026-05-20 |
| 3. Email System | 1/1 | Complete | 2026-05-20 |

---
*Roadmap created: 2026-05-20*
*Last updated: 2026-05-20 after 02-01 plan execution*
