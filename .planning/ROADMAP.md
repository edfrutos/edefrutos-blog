# Roadmap: Flask Blog CMS

## Milestones

- ✅ **v1.0 Type Safety & UX Enhancements** — Phases 1-3 (shipped 2026-05-20) — [archivo](milestones/v1.0-ROADMAP.md)
- ✅ **v1.1 Testing & Quality Foundation** — Phases 4-6 (shipped 2026-05-20) — [archivo](milestones/v1.1-ROADMAP.md)
- ✅ **v1.2 Type Safety Completion** — Phases 7-9 (shipped 2026-05-20) — [archivo](milestones/v1.2-ROADMAP.md)
- ✅ **v1.3 E2E & Browser Confidence** — Phases 10-12 (shipped 2026-05-21) — [archivo](milestones/v1.3-ROADMAP.md)
- ✅ **v1.4 Production Readiness & Observability** — Phases 13-16 (shipped 2026-05-21) — [archivo](milestones/v1.4-ROADMAP.md)
- ✅ **v1.5 Performance & Media** — Phases 17-19 (shipped 2026-05-22) — [archivo](milestones/v1.5-ROADMAP.md)
- ✅ **v1.6 Production Scale & Media Evolution** — Phases 20-23 (shipped 2026-05-22) — [archivo](milestones/v1.6-ROADMAP.md)
- ✅ **v1.7 SEO & OG Images** — Phases 24-26 (shipped 2026-05-26) — [archivo](milestones/v1.7-ROADMAP.md)
- ✅ **v1.8 SEO Crawlability & Discovery** — Phases 27-29 (shipped 2026-05-26) — [archivo](milestones/v1.8-ROADMAP.md)
- ✅ **v1.9 SEO Structured Data** — Phases 30-31 (shipped 2026-05-28) — [archivo](milestones/v1.9-ROADMAP.md)
- 🚧 **v2.0 UI Pro Max** — Phases 32-40 (in progress)

## Active Work

**Milestone Goal:** Unificar admin, auth y superficies públicas bajo DESIGN.md e Impeccable — sin emojis, sin inline styles, WCAG 2.2 AA. Solo CSS + templates.

| # | Phase | Goal | Requirements | Status |
|---|-------|------|--------------|--------|
| 32 | UI foundation | Tokens + componentes CSS compartidos | UI-01 | Complete |
| 33 | Auth templates | 2/2 | Complete    | 2026-05-28 |
| 34 | Profile | 2/2 | Complete    | 2026-05-28 |
| 35 | Admin dashboard | 2/2 | Complete    | 2026-05-28 |
| 36 | Admin post form | 2/2 | Complete    | 2026-05-28 |
| 37 | Admin users | 2/2 | Complete    | 2026-05-28 |
| 38 | Admin export | 2/2 | Complete    | 2026-05-29 |
| 39 | Public polish | Contact, blog, post, errors | UI-08 | Pending |
| 40 | A11y audit | Audit final cross-superficies | A11Y-01 | Pending |

## Phase Details

### Phase 32: UI Foundation

**Goal:** Extender `app.css` y macros Jinja con primitivas reutilizables para admin/auth.

**Depends on:** v1.9 (base Impeccable en `base.html`)

**Requirements:** UI-01

**Success Criteria:**

1. Clases documentadas en CSS para page-header, card variants, form groups, badges, empty states, admin layout grid
2. Macro(s) Jinja opcionales para page header y flash-adjacent patterns
3. Cero `style=` en templates tocados como referencia piloto (si aplica stub)
4. Tokens DESIGN.md (`--steel-blue`, spacing, radius) usados consistentemente

### Phase 33: Auth Templates

**Goal:** Pulir todas las pantallas de autenticación con registro product.

**Depends on:** Phase 32

**Requirements:** UI-02

**Success Criteria:**

1. `login`, `register`, `forgot_password`, `reset_password`, `pending` sin emojis decorativos
2. Sin `style=` inline; formularios usan clases de fase 32
3. Labels, `aria-*` y focus-visible en inputs y botones
4. E2E login/register siguen pasando sin cambios backend

### Phase 34: Profile

**Goal:** Perfil de usuario coherente con auth y admin.

**Depends on:** Phase 33

**Requirements:** UI-03

**Success Criteria:**

1. Avatar upload UI sin inline styles
2. Formulario perfil con estados error/éxito accesibles
3. Acciones (guardar, cancelar) con targets táctiles adecuados
4. Sin emojis en headings o estados vacíos

### Phase 35: Admin Dashboard

**Goal:** Dashboard admin legible y accionable.

**Depends on:** Phase 32

**Requirements:** UI-04

**Success Criteria:**

1. Stats cards con jerarquía tipográfica clara
2. Acciones rápidas con iconos CSS/SVG, no emoji
3. Tabla/listado reciente responsive
4. Page header consistente con macro/clases fase 32

### Phase 36: Admin Post Form

**Goal:** Formulario de post y modal de imagen sin deuda visual.

**Depends on:** Phase 35

**Requirements:** UI-05

**Success Criteria:**

1. Markup estático del form sin `style=` inline
2. Modal posición imagen estilizado vía CSS (overlay, grid botones, cancel)
3. Contenedor EasyMDE integrado visualmente sin rediseñar el editor
4. Funcionalidad upload/preview intacta (sin cambios backend)

### Phase 37: Admin Users

**Goal:** Gestión de usuarios profesional y accesible.

**Depends on:** Phase 35

**Requirements:** UI-06

**Plans:** 2/2 plans complete

Plans:
- [x] 37-01-PLAN.md — Admin Users CSS section in app.css (wave 1)
- [x] 37-02-PLAN.md — Migrate users.html + user_edit.html, page_header macro, tests (wave 2)

**Success Criteria:**

1. Tabla usuarios responsive con headers semánticos
2. Badges pending/active/admin accesibles (color + texto)
3. `user_edit.html` formulario alineado con fase 32
4. Filtros/tabs sin inline styles

### Phase 38: Admin Export

**Goal:** Pantalla export WordPress pulida.

**Depends on:** Phase 35

**Requirements:** UI-07

**Plans:** 2/2 plans complete

Plans:
- [x] 38-01-PLAN.md — Admin Export CSS + admin-export.js stub (wave 1)
- [x] 38-02-PLAN.md — Migrate export.html, complete JS, tests (wave 2)

**Success Criteria:**

1. Sin inline styles en layout principal
2. Estados loading/progress visibles y accesibles
3. Botones de acción con focus ring consistente
4. JS inline reducido o movido a `static/js/` si aplica (sin backend)

### Phase 39: Public Polish

**Goal:** Superficies públicas brand-aligned sin regresión SEO.

**Depends on:** Phase 32

**Requirements:** UI-08

**Plans:** 4 plans

Plans:
- [ ] 39-01-PLAN.md — Sección `/* Public */` en app.css + enhancement `.home-hero` (wave 1)
- [ ] 39-02-PLAN.md — Migrar `blog.html` y `contact.html`, tests contacto (wave 2)
- [ ] 39-03-PLAN.md — Migrar `error.html` y `errors/rate_limit.html` (wave 3)
- [ ] 39-04-PLAN.md — Pulir `post_detail.html`, gate grep SEO + smoke home (wave 4)

**Success Criteria:**

1. `contact`, `blog`, `post_detail`, `index`, `error`, `rate_limit` sin inline styles nuevos
2. Meta OG/Twitter y JSON-LD existentes intactos
3. Featured images y `<picture>` sin regresión visual
4. Coherencia tipográfica con registro brand

### Phase 40: A11y Audit

**Goal:** Verificar WCAG 2.2 AA en todas las rutas tocadas en v2.0.

**Depends on:** Phases 33–39

**Requirements:** A11Y-01

**Success Criteria:**

1. Checklist contraste/focus/landmarks documentada en verificación
2. Issues encontrados corregidos en CSS/templates
3. Skip link y nav siguen funcionando en rutas admin y públicas
4. Playwright smoke/E2E críticos en verde

---
*Last updated: 2026-05-21 — milestone v2.0 roadmap created*
