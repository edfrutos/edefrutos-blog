---
phase: 37
slug: admin-users
status: approved
shadcn_initialized: false
preset: none
created: 2026-05-28
reviewed_at: 2026-05-28
---

# Phase 37 — UI Design Contract

> Contrato visual e interacción para `admin/users.html` y `admin/user_edit.html`. Extiende fases 32–36. Fuente: 37-CONTEXT.md.

---

## Design System

| Property | Value |
|----------|-------|
| Tool | none (hereda fase 32) |
| Component library | `.admin-users-filters*`, `.admin-user-*`, reutiliza `.admin-table*`, `.profile-layout*`, `.profile-section-title`, `.auth-panel__grid`, `.form-check` |
| Icon library | none — texto solo |
| Font | System stack (hereda DESIGN.md) |

**Registro:** product admin. **Pantallas:** `users.html`, `user_edit.html`.

---

## Spacing Scale

Hereda tokens fase 32 (`--space-*`, `--radius-*`).

| Token | Usage fase 37 |
|-------|----------------|
| `--space-xs` (4px) | Filter count badge padding vertical |
| `--space-sm` (8px) | Gap filtros; form-check stack; meta rows |
| `--space-md` (16px) | Filter bar margin-bottom; self-warning padding; password grid gap |
| `--space-lg` (24px) | `.profile-layout` gap; section title spacing |
| `--space-xl` (32px) | Users table section margin-bottom |

**Layout breakpoints:**

| Breakpoint | Rule |
|------------|------|
| `<640px` | `.profile-layout` 1 column (existente); `.auth-panel__grid` 1 column (existente) |

**Exceptions:**

| Value | Reason |
|-------|--------|
| 64×64px admin user avatar | Sidebar summary circle — smaller than profile 96px upload target |
| 44px min-height | WCAG — filter buttons, table row actions |
| Horizontal scroll | `.admin-table-wrap` on narrow viewports |

---

## Typography

Hereda escala fase 32 — **2 weights:** 400, 600. **4 roles:**

| Role | Size | Weight | Line Height | CSS hook |
|------|------|--------|-------------|----------|
| Label | 14px (0.875em) | 600 | 1.4 | table headers, filter labels, form-check strong, meta labels |
| Body | 16px (1em) | 400 | 1.7 | table cells, form inputs, filter buttons |
| Heading | 20px (1.25em) | 600 | 1.35 | `.admin-page-header__title`, `.empty-state__heading` |
| Meta | 14px (0.875em) | 400 | 1.4 | `.admin-table__date`, `.admin-table__email`, `.admin-user-meta`, role muted |

**Exception:** `.admin-user-avatar__initial` letter — `font-size: 1.75em` inside 64px circle (decorative, not page role).

**Subtitle pending:** `.admin-page-header__subtitle--alert` — Meta role + `color: var(--error-text)`.

---

## Color

Hereda 60/30/10 fase 32.

| Role | Token | Usage fase 37 |
|------|-------|----------------|
| Dominant (60%) | `--light` | Page background |
| Secondary (30%) | `--surface` | Cards, table |
| Accent (10%) | `--primary` | Active filter tab (`.btn-primary`), focus rings, Guardar cambios |
| Destructive | `--error` / `--error-*` | Desactivado badge, Eliminar button, pending subtitle |

**Accent reserved for (exhaustive):**

- Active filter tab (`.btn-primary`)
- Primary **Guardar cambios**
- Focus rings on filters, table actions, form controls
- Outline buttons (Volver al panel, Volver a usuarios, Cancelar)
- **Not** accent: badge fills (semantic), self-warning box (warning tokens), inactive filter tabs

**Badge mapping:**

| Estado | Class | Tokens |
|--------|-------|--------|
| Activo | `.badge-success` | `--success-bg/text` |
| Pendiente | `.badge-warning` | `--warning-bg/text` |
| Desactivado | `.badge-deactivated` | `--error-bg`, `--error-text` |
| Admin | `.badge-info` | `--info-bg/text` |

---

## Visual Hierarchy

### Users list (`users.html`)

1. **Focal point:** **Usuarios** title + filter tabs
2. **Secondary:** users table
3. **Tertiary:** row actions (Editar, Aprobar, …)
4. **Quaternary:** empty state when no rows

```
page_header (Usuarios + subtitle pending | Volver al panel)
└── .admin-users-filters [4 filter links]
└── .admin-users-section
    ├── .card.card--flush > .admin-table-wrap > .admin-table
    └── OR empty_state
```

### User edit (`user_edit.html`)

1. **Focal point:** **Editar usuario** + form fields
2. **Secondary:** sidebar avatar + badges
3. **Tertiary:** permission checkboxes; password optional section
4. **Quaternary:** self-edit warning; Cancelar

```
page_header (Editar usuario + @username | Volver a usuarios)
└── .profile-layout
    ├── .admin-user-sidebar.card (avatar, badges, meta, self-warning)
    └── .admin-user-form.card (sections + actions)
```

---

## Component Inventory (Phase 37)

New CSS section: `/* Admin Users */` in `app.css` after `/* EasyMDE */`.

### Users filters

```css
.admin-users-filters {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-sm);
    margin-bottom: var(--space-md);
}

.admin-users-filters__count {
    display: inline-block;
    background: var(--surface);
    color: var(--error-text);
    border-radius: var(--radius-lg);
    padding: 0 var(--space-sm);
    font-size: 0.875em;
    font-weight: 600;
    margin-left: var(--space-xs);
    line-height: 1.4;
}

.admin-users-section {
    margin-bottom: var(--space-xl);
}

.admin-page-header__subtitle--alert {
    color: var(--error-text);
}
```

### Badge deactivated (add to badge block in app.css)

```css
.badge-deactivated {
    background: var(--error-bg);
    color: var(--error-text);
}
```

### Table cell helpers (extend admin-table from fase 35)

```css
.admin-table__email {
    font-size: 0.875em;
}

.admin-table__subname {
    font-size: 0.875em;
    color: var(--text-muted);
}

.admin-table__role-muted {
    font-size: 0.875em;
    color: var(--text-muted);
}
```

Reuse: `.admin-table__date`, `.admin-table__actions`, `.admin-table__inline-form`.

### Admin user edit sidebar

```css
.admin-user-sidebar {
    text-align: center;
}

.admin-user-avatar {
    width: 64px;
    height: 64px;
    border-radius: 50%;
    background: linear-gradient(135deg, var(--primary), var(--secondary));
    color: white;
    font-size: 1.75em;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto var(--space-md);
}

.admin-user-meta {
    margin-top: var(--space-md);
    display: flex;
    flex-direction: column;
    gap: var(--space-sm);
    font-size: 0.875em;
    color: var(--text-muted);
    text-align: left;
    line-height: 1.4;
}

.admin-user-self-warning {
    margin-top: var(--space-md);
    padding: var(--space-sm) var(--space-md);
    background: var(--warning-bg);
    border: 1px solid var(--warning-border, #fcd34d);
    border-radius: var(--radius-md);
    font-size: 0.875em;
    color: var(--warning-text, #92400e);
    text-align: left;
    line-height: 1.4;
}

.admin-user-form-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: var(--space-lg);
    padding-top: var(--space-md);
    border-top: 1px solid var(--border);
    flex-wrap: wrap;
    gap: var(--space-sm);
}
```

### Form checks (permissions)

```css
.form-check-list {
    display: flex;
    flex-direction: column;
    gap: var(--space-md);
    margin-bottom: var(--space-lg);
}

.form-check {
    display: flex;
    align-items: flex-start;
    gap: var(--space-sm);
    cursor: pointer;
    font-weight: 400;
}

.form-check input[type="checkbox"] {
    width: auto;
    margin-top: 0.2em;
    accent-color: var(--primary);
    flex-shrink: 0;
}

.form-check__hint {
    display: block;
    font-size: 0.875em;
    color: var(--text-muted);
    font-weight: 400;
    line-height: 1.4;
    margin-top: var(--space-xs);
}

.form-check--disabled {
    opacity: 0.5;
    pointer-events: none;
}
```

### Reused from prior phases

| Class / macro | Usage |
|---------------|-------|
| `page_header` | Both screens |
| `empty_state` | users.html no results |
| `.admin-table*` | users list |
| `.profile-layout` | user_edit grid |
| `.profile-section-title` | Form section headings |
| `.auth-panel__grid` | Nombre / Apellidos row |
| `.auth-panel__grid` password row | optional 2-col at ≥640px — reuse same grid class |

### Template structure — users.html

```jinja
{% from 'macros/ui.html' import page_header, empty_state %}

{% set subtitle = none %}
{% if pending_count > 0 %}
  {% set subtitle = pending_count ~ ' usuario' ~ ('s' if pending_count != 1 else '') ~ ' pendiente' ~ ('s' if pending_count != 1 else '') ~ ' de aprobación' %}
{% endif %}

{% call page_header('Usuarios', subtitle) %}
<a href="{{ url_for('admin.dashboard') }}" class="btn btn-outline btn-sm">Volver al panel</a>
{% endcall %}

<div class="admin-users-filters">...</div>
```

**Subtitle alert (pending):** Aplicar clase `.admin-page-header__subtitle--alert` cuando `pending_count > 0` — extender macro `page_header` con param opcional `subtitle_class` o markup equivalente sin `style=` inline.

### Template structure — user_edit.html

```jinja
{% call page_header('Editar usuario', '@' ~ user.username) %}
<a href="{{ url_for('admin.users') }}" class="btn btn-outline btn-sm">Volver a usuarios</a>
{% endcall %}

<div class="profile-layout">
  <div class="admin-user-sidebar card">...</div>
  <div class="admin-user-form card">...</div>
</div>
```

---

## Copywriting Contract

### users.html

| Element | Copy |
|---------|------|
| Page title | **Usuarios** |
| Subtitle (pending) | **{N} usuario(s) pendiente(s) de aprobación** |
| Header action | **Volver al panel** |
| Filter: all | **Todos** |
| Filter: pending | **Pendientes** |
| Filter: active | **Activos** |
| Filter: inactive | **Desactivados** |
| Table headers | **Usuario** · **Email** · **Estado** · **Rol** · **Registro** · **Último acceso** · **Acciones** |
| Badge Activo | **Activo** |
| Badge Pendiente | **Pendiente** |
| Badge Desactivado | **Desactivado** |
| Badge Admin | **Admin** |
| Role non-admin | **Usuario** |
| Action Editar | **Editar** |
| Action Aprobar | **Aprobar** |
| Action Desactivar | **Desactivar** |
| Action admin toggle | **Hacer admin** / **Quitar admin** |
| Action Eliminar | **Eliminar** |
| Confirm desactivar | **¿Desactivar a {username}?** |
| Confirm eliminar | **¿Eliminar permanentemente a {username}? Esta acción no se puede deshacer.** |
| Empty heading | **No hay usuarios con este filtro** |
| Empty body | **Prueba otro filtro o espera nuevas solicitudes de registro.** |
| Empty macro | `empty_state(..., show_icon=False)` — sin icono emoji |
| Last login empty | **—** |

### user_edit.html

| Element | Copy |
|---------|------|
| Page title | **Editar usuario** |
| Subtitle | **@{username}** |
| Header action | **Volver a usuarios** |
| Section 1 | **Datos de la cuenta** |
| Section 2 | **Estado y permisos** |
| Section 3 | **Cambiar contraseña** (hint: *(opcional)*) |
| Checkbox approved | **Cuenta aprobada** — hint: El usuario puede iniciar sesión |
| Checkbox active | **Cuenta activa** — hint: Desactiva para bloquear sin eliminar |
| Checkbox admin | **Administrador** — hint: Acceso total al panel de administración |
| Self-edit warning | **Estás editando tu propia cuenta** |
| Meta registro | **Registro:** {fecha} |
| Meta last login | **Último acceso:** {fecha} / **Nunca ha accedido** |
| Meta posts | **Posts:** {N} |
| Password hint | Deja estos campos vacíos para no cambiar la contraseña. |
| Cancel | **Cancelar** |
| Submit | **Guardar cambios** |

**Prohibido:** Submit, OK, emojis (⚠️ ✏️ 👥 📅 🔑 📝 💾), flechas decorativas ← en CTAs.

---

## Accessibility Contract (WCAG 2.2 AA)

| Pattern | Requirement |
|---------|-------------|
| Page heading | Single `<h1>` via `page_header` per screen |
| Filter tabs | Links with visible text; active state via `.btn-primary` + `aria-current="page"` on active filter |
| Table | `.admin-table` with `<thead>`, `scope="col"` on `<th>` |
| Badges | Text label always (Activo/Pendiente/Desactivado/Admin) — not color-only |
| Empty state | `empty_state` macro with heading + body |
| Form checks | `<label>` wraps checkbox + text; disabled admin uses `.form-check--disabled` + `disabled` input |
| Confirm dialogs | Browser `confirm()` on Desactivar/Eliminar — accepted |
| Focus | `:focus-visible` on filters, buttons, inputs |
| Self-warning | Text readable; warning colors meet contrast on `--warning-bg` |

---

## Screen Migration Checklist

| Item | Remove `style=` | Remove `<style>` | Remove emoji | New CSS | admin-table | a11y |
|------|-----------------|------------------|--------------|---------|-------------|------|
| users.html | required | n/a | required | required | required | required |
| user_edit.html | required | required | required | required | n/a | required |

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

## Compliance (37-CONTEXT.md)

| Decision | UI-SPEC |
|----------|---------|
| D-01 page_header + pending subtitle | ✓ |
| D-02 Volver al panel | ✓ copy |
| D-03 admin-users-filters | ✓ |
| D-04 filter count badge | ✓ |
| D-05 admin-table | ✓ |
| D-06 inline forms | ✓ reuse |
| D-07 text actions | ✓ |
| D-08 confirm() | ✓ |
| D-09 self row logic | ✓ unchanged |
| D-10 badge deactivated | ✓ |
| D-11 semantic badges | ✓ |
| D-12 empty_state | ✓ |
| D-13 profile-layout | ✓ |
| D-14 sidebar meta | ✓ |
| D-15 user edit header | ✓ |
| D-16 section titles | ✓ |
| D-17 auth-panel__grid | ✓ |
| D-18 form-check | ✓ |
| D-19 self-warning | ✓ |
| D-20 Guardar cambios | ✓ |
| D-21 no embedded style | ✓ |
| D-22–25 scope | ✓ |

---

*Phase: 37-admin-users*
*Generated: 2026-05-28*
