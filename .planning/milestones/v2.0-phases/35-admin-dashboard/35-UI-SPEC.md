---
phase: 35
slug: admin-dashboard
status: approved
shadcn_initialized: false
preset: none
created: 2026-05-28
reviewed_at: 2026-05-28
---

# Phase 35 — UI Design Contract

> Contrato visual e interacción para `admin/dashboard.html`. Extiende fase 32. Fuente: 35-CONTEXT.md.

---

## Design System

| Property | Value |
|----------|-------|
| Tool | none (hereda fase 32) |
| Component library | `.admin-page-header*`, `.admin-stats*`, `.admin-quick-actions`, `.admin-table*` en `app.css` |
| Icon library | none — texto solo (D-12) |
| Font | System stack (hereda DESIGN.md) |

**Registro:** product admin. **Pantalla única:** `dashboard.html`.

---

## Spacing Scale

Hereda tokens fase 32 (`--space-*`, `--radius-*`).

| Token | Usage fase 35 |
|-------|----------------|
| `--space-sm` (8px) | Gap en `.admin-quick-actions`, tag row gap |
| `--space-md` (16px) | Stat card padding; table cell padding (existente) |
| `--space-lg` (24px) | Gap entre secciones dashboard; stats grid gap |
| `--space-xl` (32px) | Margin below stats row |

**Layout breakpoints:**

| Breakpoint | Rule |
|------------|------|
| ≥1024px | `.admin-stats` 4 columns |
| 640–1023px | `.admin-stats` 2 columns |
| `<640px` | `.admin-stats` 1 column |

**Exceptions:**

| Value | Reason |
|-------|--------|
| 44px min-height | WCAG — buttons in table and quick actions |
| Horizontal scroll | `.admin-table-wrap` overflow-x auto on narrow viewports |

---

## Typography

Hereda escala fase 32 — **2 weights:** 400, 600. **4 roles:**

| Role | Size | Weight | CSS hook |
|------|------|--------|----------|
| Label | 14px (0.875em) | 600 | `.admin-stat-card__label`, table headers |
| Body | 16px (1em) | 400 | table body, quick action text |
| Heading | 20px (1.25em) | 600 | `.admin-page-header__title`, `.empty-state__heading` |
| Stat value | 28px (1.75em) | 600 | `.admin-stat-card__value` — Display role reservado admin |

**Subtitle:** `.admin-page-header__subtitle` — 14px/400 muted (existente).

---

## Color

Hereda 60/30/10 fase 32.

| Role | Token | Usage fase 35 |
|------|-------|----------------|
| Dominant (60%) | `--light` | Page background |
| Secondary (30%) | `--surface` | Stat cards, table card |
| Accent (10%) | `--primary` | Primary CTAs, stat card link hover, pending highlight |
| Destructive | `--error` | Eliminar button (`.btn-danger`) |

**Accent reserved for (exhaustive):**

- Primary buttons: **Nuevo post**, **Crear primer post**, **Editar**
- Stat card link state (pending users > 0)
- Focus rings on interactive elements
- Outline buttons in quick actions
- **Not** accent: stat card backgrounds (neutral `--surface`), table row backgrounds, badge fills (semantic badges keep existing colors)

**Stat cards:** background `--surface`, border 1px `--border`, radius `--radius-lg`.

**Pending stat highlight:** when `pending_users > 0`, optional modifier `.admin-stat-card--alert` with border-color `--warning` or badge-warning tone — text still readable.

---

## Visual Hierarchy

### Dashboard page

1. **Focal point:** `.admin-page-header__title` **Panel de administración** + primary **Nuevo post** (header)
2. **Secondary:** stat cards row (4 metrics)
3. **Tertiary:** quick actions bar → posts table
4. **Quaternary:** row actions (Ver, Editar, Publicar/Despublicar, Eliminar)

**Layout stack:**

```
page_header (title + subtitle | Nuevo post)
└── .admin-stats [4 cards]
└── .admin-quick-actions [3 links]
└── .admin-posts-section
    ├── .card.card--flush > .admin-table-wrap > table.admin-table (posts[:10])
    └── details.admin-posts-more (if posts|length > 10)
└── OR empty_state + CTA (no posts)
```

---

## Component Inventory (Phase 35)

New CSS section: `/* Admin Dashboard */` in `app.css` (after `/* Profile */` or before `.admin-page-header` block — keep admin-page-header shared).

### Stats grid

```css
.admin-stats {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: var(--space-lg);
    margin-bottom: var(--space-xl);
}

@media (max-width: 1023px) {
    .admin-stats { grid-template-columns: repeat(2, 1fr); }
}

@media (max-width: 639px) {
    .admin-stats { grid-template-columns: 1fr; }
}

.admin-stat-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: var(--space-md);
    text-align: center;
}

.admin-stat-card__label {
    font-size: 0.875em;
    font-weight: 600;
    color: var(--text-muted);
    margin-bottom: var(--space-xs);
}

.admin-stat-card__value {
    font-size: 1.75em;
    font-weight: 600;
    color: var(--dark);
    line-height: 1.2;
}

.admin-stat-card--link {
    display: block;
    text-decoration: none;
    color: inherit;
    transition: border-color 0.2s, box-shadow 0.2s;
}

.admin-stat-card--link:hover,
.admin-stat-card--link:focus-visible {
    border-color: var(--primary);
    box-shadow: 0 0 0 2px var(--primary-focus, rgba(47, 79, 111, 0.2));
}

.admin-stat-card--alert {
    border-color: var(--warning, #b45309);
}
```

### Quick actions

```css
.admin-quick-actions {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-sm);
    margin-bottom: var(--space-lg);
}

.admin-posts-section {
    margin-bottom: var(--space-lg);
}

.admin-posts-more {
    margin-top: var(--space-md);
}

.admin-posts-more summary {
    cursor: pointer;
    font-weight: 600;
    color: var(--primary);
    padding: var(--space-sm) 0;
}

.admin-table-wrap {
    overflow-x: auto;
}

.admin-table__date {
    font-size: 0.875em;
    color: var(--text-muted);
}

.admin-table__tags {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-xs);
    margin-top: var(--space-xs);
}

.admin-table__actions {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-sm);
}

.admin-table__inline-form {
    display: inline;
}
```

### Reused from phase 32

| Class / macro | Usage |
|---------------|-------|
| `page_header` | Title + subtitle + Nuevo post in actions |
| `empty_state` | No posts state |
| `.admin-table` | Post listing tables |
| `.card--flush` | Table container |
| `.badge-*` | Estado, tags |

### Template structure

```jinja
{% from 'macros/ui.html' import page_header, empty_state %}

{% set drafts = posts|length - published %}
{% set subtitle = published ~ ' publicado' ~ ('s' if published != 1 else '') ~ ' · ' ~ drafts ~ ' borrador' ~ ('es' if drafts != 1 else '') %}

{% call page_header('Panel de administración', subtitle) %}
<a href="{{ url_for('admin.post_new') }}" class="btn btn-primary btn-sm">Nuevo post</a>
{% endcall %}

<div class="admin-stats">...</div>
<div class="admin-quick-actions">...</div>

{% if posts %}
  {# table posts[:10] #}
  {% if posts|length > 10 %}
  <details class="admin-posts-more">
    <summary>Ver todos ({{ posts|length }})</summary>
    {# table posts[10:] #}
  </details>
  {% endif %}
{% else %}
  <div class="card">
    {{ empty_state('Sin posts todavía', 'Crea el primer artículo del blog.') }}
    <p class="text-center mt-2"><a href="..." class="btn btn-primary">Crear primer post</a></p>
  </div>
{% endif %}
```

**Table row actions:** reuse existing routes; delete keeps `confirm('¿Eliminar «{{ post.title }}»? Esta acción no se puede deshacer.')`.

---

## Copywriting Contract

| Element | Copy |
|---------|------|
| Page title | **Panel de administración** |
| Subtitle | `{published} publicado(s) · {drafts} borrador(es)` — pluralización Jinja |
| Header CTA | **Nuevo post** (sin prefijo +) |
| Stat labels | **Total posts** · **Publicados** · **Borradores** · **Usuarios pendientes** |
| Quick action 1 | **Nuevo post** |
| Quick action 2 | **Exportar WordPress** (not Exportar WP, not ⬇) |
| Quick action 3 | **Gestionar usuarios** |
| Table section heading | optional **Posts recientes** (h2 `.profile-section-title` or `.admin-section-title`) — discretion |
| Details summary | **Ver todos ({N})** |
| Empty heading | **Sin posts todavía** |
| Empty body | **Crea el primer artículo del blog.** |
| Empty CTA | **Crear primer post** |
| Row: Ver | **Ver** |
| Row: Editar | **Editar** |
| Row: toggle | **Publicar** / **Despublicar** |
| Row: delete | **Eliminar** |
| Delete confirm | **¿Eliminar «{title}»? Esta acción no se puede deshacer.** |
| Badges | **Publicado** · **Borrador** |

**Prohibido:** Submit, OK, emojis (⬇ 📝 +), flechas decorativas en CTAs.

---

## Accessibility Contract (WCAG 2.2 AA)

| Pattern | Requirement |
|---------|-------------|
| Page heading | Single `<h1>` via `page_header` |
| Stat cards | `<dl>` or div with `role="group"` + aria-label per card; linked card uses `<a>` with descriptive text |
| Table | `<table class="admin-table">` with `<thead>`, scope on `<th>` |
| Details | Native `<details>/<summary>` — keyboard accessible |
| Delete confirm | Browser `confirm()` — accepted D-15 |
| Focus | `:focus-visible` on links, buttons, summary |
| Badges | Text label always present (Publicado/Borrador) — not color-only |
| Horizontal scroll | `.admin-table-wrap` with focusable content; table min-width if needed |

---

## Screen Migration Checklist

| Item | Remove `style=` | Remove emoji | New CSS | admin-table | a11y |
|------|-----------------|--------------|---------|-------------|------|
| dashboard.html | required | ⬇ 📝 | required | required | required |

**Remove:** generic `<table>` without class — use `.admin-table`.

---

## Registry Safety

| Registry | Blocks Used | Safety Gate |
|----------|-------------|-------------|
| none | — | not applicable |

---

## Checker Sign-Off

- [x] Dimension 1 Copywriting: PASS
- [x] Dimension 2 Visuals: PASS
- [x] Dimension 3 Color: PASS
- [x] Dimension 4 Typography: PASS
- [x] Dimension 5 Spacing: PASS
- [x] Dimension 6 Registry Safety: PASS

**Approval:** approved 2026-05-28

---

## Compliance (35-CONTEXT.md)

| Decision | UI-SPEC |
|----------|---------|
| D-01 4 stat cards | ✓ `.admin-stats` grid |
| D-02 Jinja values | ✓ template structure |
| D-03 pending link | ✓ `.admin-stat-card--link` |
| D-04 page_header | ✓ |
| D-05 quick actions | ✓ `.admin-quick-actions` |
| D-06 no ⬇ emoji | ✓ copy table |
| D-07 posts[:10] | ✓ |
| D-08 details Ver todos | ✓ `.admin-posts-more` |
| D-09 admin-table + inline-form | ✓ |
| D-10 empty_state macro | ✓ |
| D-11 no 📝 | ✓ |
| D-12 text only icons | ✓ |
| D-15 confirm delete | ✓ |

---

*Phase: 35-admin-dashboard*
*Generated: 2026-05-28*
