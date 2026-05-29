# Requirements: Flask Blog CMS

**Defined:** 2026-05-21
**Milestone:** v2.0 — UI Pro Max
**Core Value:** Código que inspire confianza — type-safe, predecible, fácil de extender

## v2.0 Requirements

### UI Foundation

- [x] **UI-01**: `app.css` expone tokens y clases reutilizables para admin/auth (cards, page headers, form layout, badges, empty states) alineados con DESIGN.md; templates usan clases en lugar de `style=` inline

### Auth

- [x] **UI-02**: Login, register, forgot password, reset password y pending usan componentes compartidos, sin emojis decorativos, con estados focus/hover/error accesibles y markup semántico coherente con `base.html`

### Profile

- [x] **UI-03**: Perfil de usuario (`auth/profile.html`) unificado con registro product: avatar, formulario y acciones sin inline styles ni emojis

### Admin — Dashboard

- [ ] **UI-04**: Dashboard admin presenta stats, acciones rápidas y listados recientes con layout consistente, iconografía CSS/SVG (no emoji), y jerarquía visual clara

### Admin — Post Form

- [ ] **UI-05**: Formulario de post (crear/editar) sin inline styles en markup estático; modal de posición de imagen estilizado vía CSS; JS inline mínimo solo donde el comportamiento lo exija (sin cambios backend)

### Admin — Users

- [x] **UI-06**: Listado de usuarios y edición (`admin/users.html`, `admin/user_edit.html`) con tabla responsive, filtros/tabs y badges de estado accesibles

### Admin — Export

- [x] **UI-07**: Pantalla de exportación WordPress sin inline styles; progreso y acciones con componentes compartidos

### Public

- [x] **UI-08**: Contact, blog, post detail, index, error y rate_limit pulidos con tokens brand; sin regresión en SEO meta/JSON-LD existentes

### Accessibility

- [x] **A11Y-01**: Audit final cross-superficies: contraste, focus-visible, landmarks, labels, targets ≥44px donde aplique; cumplimiento WCAG 2.2 AA en rutas tocadas

## Future Requirements

Deferred a milestone futuro.

| ID | Requirement | Reason deferred |
|----|-------------|-----------------|
| SEO-08 | hreflang / i18n SEO | Blog monolingüe español por ahora |
| SEO-09 | BreadcrumbList JSON-LD | Nice-to-have tras structured data base |
| UI-09 | Email templates HTML polish | Fuera de scope css-only v2.0 |
| UI-10 | Dark mode | No solicitado en v2.0 |

## Out of Scope

| Feature | Reason |
|---------|--------|
| Cambios backend (views, models, routes) | Restricción milestone v2.0 |
| Templates email (`templates/email/`) | Clientes email requieren inline styles |
| Nuevo framework CSS (Tailwind, Bootstrap) | Mantener CSS custom + tokens existentes |
| Rediseño EasyMDE | Editor fuera de alcance; solo contenedor/wrapper |
| Dark mode | Deferred UI-10 |
| hreflang / i18n | Deferred SEO-08 |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| UI-01 | Phase 32 | Complete |
| UI-02 | Phase 33 | Complete |
| UI-03 | Phase 34 | Complete |
| UI-04 | Phase 35 | Pending |
| UI-05 | Phase 36 | Pending |
| UI-06 | Phase 37 | Complete |
| UI-07 | Phase 38 | Complete |
| UI-08 | Phase 39 | Complete |
| A11Y-01 | Phase 40 | Complete |

**Coverage:**
- v2.0 requirements: 9 total
- Mapped to phases: 9
- Unmapped: 0 ✓

---
*Requirements defined: 2026-05-21*
*Last updated: 2026-05-21 after milestone v2.0 scoping*
