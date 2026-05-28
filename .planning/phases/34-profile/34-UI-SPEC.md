---
phase: 34
slug: profile
status: approved
shadcn_initialized: false
preset: none
created: 2026-05-28
reviewed_at: 2026-05-28
---

# Phase 34 — UI Design Contract

> Contrato visual e interacción para `auth/profile.html`. Extiende fases 32–33. Fuente: 34-CONTEXT.md.

---

## Design System

| Property | Value |
|----------|-------|
| Tool | none (hereda fase 32) |
| Component library | `.admin-page-header*`, `.auth-panel__grid`, `.password-field`, `.profile-*`, `.avatar-*` en `app.css` |
| Icon library | none — texto solo |
| Font | System stack (hereda DESIGN.md) |

**Registro:** product. **Pantalla única:** `profile.html` (usuario autenticado).

---

## Spacing Scale

Hereda tokens fase 32 (`--space-*`, `--radius-*`). Sin nuevos tokens globales.

| Token | Usage fase 34 |
|-------|----------------|
| `--space-sm` (8px) | Gap en `.profile-meta` badges stack |
| `--space-md` (16px) | Avatar drop zone padding; grid gap nombre/apellidos; sidebar internal gaps |
| `--space-lg` (24px) | `.profile-layout` column gap; section title margin-bottom; `.profile-actions` margin-top |
| `--space-xl` (32px) | Sidebar meta block padding-top |

**Layout breakpoint:** `@media (max-width: 639px)` — `.profile-layout` single column (aligned with `.auth-panel__grid`).

**Exceptions (justified):**

| Value | Reason |
|-------|--------|
| 96×96px avatar | Fixed circle size — upload target, not spacing grid |
| 44px min-height | WCAG target size — buttons, avatar wrapper click target area |
| 3px avatar border | Visual ring on photo — not layout spacing |

**Prohibido:** `10px` border-radius on drop zone — use `--radius-md` (8px) or `--radius-lg` (12px).

---

## Typography

Hereda escala fase 32 — **2 weights:** 400, 600. **4 roles max:**

| Role | Size | Weight | Line Height | CSS hook |
|------|------|--------|-------------|----------|
| Label | 14px (0.875em) | 600 | 1.4 | form labels, drop zone hint, meta dates |
| Body | 16px (1em) | 400 | 1.7 | inputs, sidebar name/email, section copy |
| Heading | 20px (1.25em) | 600 | 1.35 | `.admin-page-header__title` — **Mi perfil** |
| Section | 16px (1em) | 600 | 1.35 | `.profile-section-title` — Datos personales / Cambiar contraseña |

**Exception:** `.avatar-initial` letter — `font-size: 2.4em` decorative inside 96px circle (not a page-level type role).

---

## Color

Hereda 60/30/10 fase 32. Sin cambios de paleta.

| Role | Token | Usage fase 34 |
|------|-------|----------------|
| Dominant (60%) | `--light` | Page background |
| Secondary (30%) | `--surface` | `.card` sidebar + form |
| Accent (10%) | `--primary` | Primary CTA, drop zone accent text, focus rings, links |
| Destructive | `--error` | `.btn-danger` — Eliminar foto |

**Accent reserved for (exhaustive):**

- Primary button **Guardar cambios** (`.btn-primary`)
- Drop zone hover border/background (`--primary` border, `#f0f4ff` fill — existing pattern)
- Drop zone lead text (`color: var(--primary)` on strong line)
- Focus rings on inputs, avatar wrapper, drop zone
- Outline buttons (Volver, Cancelar)
- **Not** accent: avatar gradient initial, sidebar meta text, disabled username field background

**Avatar overlay:** `rgba(0,0,0,0.45)` scrim — neutral, not accent.

**Disabled field:** background `#f3f4f6` via `.form-control--disabled` — neutral gray, not accent.

---

## Visual Hierarchy

### Profile page (`profile.html`)

1. **Focal point:** `.admin-page-header__title` **Mi perfil** + primary CTA **Guardar cambios** (form footer)
2. **Secondary:** sidebar avatar + drop zone; form fields (nombre, email)
3. **Tertiary:** meta info (badges, fechas); optional password section; **Volver** header link; **Cancelar**

**Layout pattern:**

```
page_header (Mi perfil | Volver)
└── .profile-layout [grid 1fr 2fr]
    ├── .profile-sidebar.card (avatar, drop, delete, meta)
    └── .profile-form.card (sections + actions)
```

**Sidebar focal:** avatar circle (96px) — largest visual element in column.

**No icon-only actions:** overlay shows text **Cambiar foto** only (no 📷). Delete button text **Eliminar foto** (no 🗑).

---

## Component Inventory (Phase 34)

New CSS section: `/* Profile */` in `app.css` (after `/* Admin & Auth */`).

### Layout

| Class | Purpose |
|-------|---------|
| `.profile-layout` | `display: grid; grid-template-columns: 1fr 2fr; gap: var(--space-lg); align-items: start` |
| `.profile-sidebar` | `.card.text-center` — avatar column |
| `.profile-form` | `.card` — edit form column |
| `.profile-section-title` | Section h2 with bottom border; margin/padding per spacing table |
| `.profile-meta` | User info block below avatar (name, email, badges, dates) |
| `.profile-actions` | Flex row footer: Cancelar left, Guardar cambios right; border-top separator |
| `.form-control--disabled` | Disabled username: `background: #f3f4f6; color: var(--text-muted); cursor: not-allowed` |

```css
.profile-layout {
    display: grid;
    grid-template-columns: 1fr 2fr;
    gap: var(--space-lg);
    align-items: start;
}

@media (max-width: 639px) {
    .profile-layout {
        grid-template-columns: 1fr;
    }
}
```

### Avatar upload (migrate from embedded `<style>`)

| Class | Purpose |
|-------|---------|
| `.avatar-wrapper` | 96×96 relative; centered; cursor pointer; min 44×44 hit area via padding if needed |
| `.avatar-img` | 96×96 circle; `object-fit: cover`; border 3px `--border` |
| `.avatar-initial` | Gradient circle fallback; initial letter centered |
| `.avatar-overlay` | Hover scrim; opacity 0→1; text **Cambiar foto** |
| `.avatar-drop-zone` | Dashed border; `--radius-md`; padding `--space-md`; dragover state `.dragover` |
| `.avatar-drop-zone.dragover` | `border-color: var(--primary); background: #f0f4ff` |

**Remove:** `.avatar-camera` emoji span — overlay is text-only.

**JS (inline template):** preserve preview, click-to-file, drag-drop, 2 MB client validation via `alert()`. Toggle display initial/preview via class (prefer `.is-hidden` utility over inline `style.display`).

### Reused from prior phases

| Class / macro | Usage |
|---------------|-------|
| `page_header` macro | Title **Mi perfil** + **Volver** in actions |
| `.auth-panel__grid` | first_name / last_name row |
| `.password-field` + `.password-toggle` | optional password change (2 fields) |
| `.btn`, `.btn-primary`, `.btn-outline`, `.btn-danger`, `.btn-sm` | actions |
| `.badge`, `.badge-info` | Administrador badge |
| `.form-group`, `.text-muted` | form structure |

### Template structure

```jinja
{% from 'macros/ui.html' import page_header %}

{% call page_header('Mi perfil') %}
<a href="{{ url_for('main.blog') }}" class="btn btn-outline btn-sm">Volver</a>
{% endcall %}

<div class="profile-layout">
  <div class="profile-sidebar card">...</div>
  <div class="profile-form card">
    <form id="profileForm" method="POST" enctype="multipart/form-data">...</form>
  </div>
</div>
```

**Remove:** all `<style>` blocks and `style=` attributes from template.

---

## Copywriting Contract

| Element | Copy |
|---------|------|
| Page title | **Mi perfil** |
| Header action | **Volver** (sin ←) |
| Drop zone lead | **Arrastra una foto aquí** |
| Drop zone hint | o haz clic en el avatar |
| Drop zone formats | JPG, PNG, GIF, WEBP · máx 2 MB |
| Avatar overlay | **Cambiar foto** |
| Delete avatar CTA | **Eliminar foto** |
| Delete confirm (browser) | **¿Eliminar la foto de perfil?** |
| Section 1 title | **Datos personales** |
| Section 2 title | **Cambiar contraseña** |
| Section 2 hint | (opcional) — suffix in title or `small.text-muted`: Deja estos campos vacíos si no quieres cambiar la contraseña. |
| Username helper | El nombre de usuario no se puede cambiar. |
| Primary CTA | **Guardar cambios** |
| Secondary CTA | **Cancelar** |
| Password toggle | **Mostrar** / **Ocultar** |
| Client size error | La imagen es demasiado grande. Máximo 2 MB. |
| Admin badge | **Administrador** |
| Meta date | Miembro desde {month year} |
| Meta last login | Último acceso: {datetime} |

**Prohibido:** Submit, OK, Guardar (solo), Save, emojis (👤 📷 🗑 💾), flecha decorativa ← en links.

---

## Accessibility Contract (WCAG 2.2 AA)

### Autocomplete map

| Field | autocomplete |
|-------|--------------|
| first_name | `given-name` |
| last_name | `family-name` |
| email | `email` |
| password (optional) | `new-password` |
| password2 (optional) | `new-password` |

### ARIA and interaction

| Pattern | Requirement |
|---------|-------------|
| Avatar wrapper | `title="Haz clic para cambiar la foto"` or visible label association; keyboard: wrapper focusable or linked file input via label |
| File input | `accept="image/jpeg,image/png,image/gif,image/webp"`; associated with drop zone via click handlers |
| Drop zone | `role="button"` + `tabindex="0"` + `aria-label="Subir foto de perfil"` OR visible instructions (drop zone text satisfies) |
| Password toggles | `aria-controls`, `aria-pressed`, text Mostrar/Ocultar |
| Disabled username | `disabled` attribute + `.form-control--disabled`; helper text in `<small>` |
| Delete form | separate POST form with CSRF; `confirm()` on submit |
| Focus | `:focus-visible` on avatar wrapper, drop zone, all buttons/inputs |
| Section headings | `<h2 class="profile-section-title">` — proper heading hierarchy under page `<h1>` |

### Error states

Server validation via flash messages (unchanged). Client-only: 2 MB alert for oversized image.

---

## Screen Migration Checklist

| Item | Remove `style=` | Remove emoji | New CSS classes | password-field | a11y pass |
|------|-------------------|--------------|-----------------|----------------|-----------|
| profile.html | required | 👤📷🗑💾 | required | required (2 fields) | required |

**Embedded `<style>` block:** delete entirely — rules move to `app.css` Profile section.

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

## Compliance (34-CONTEXT.md)

| Decision | UI-SPEC |
|----------|---------|
| D-01 sidebar + form 2 cols | ✓ `.profile-layout` |
| D-02 page_header Mi perfil + Volver | ✓ template structure |
| D-03 auth-panel__grid names | ✓ reuse |
| D-04 full avatar UX | ✓ classes + JS spec |
| D-05 overlay sin 📷 | ✓ text Cambiar foto |
| D-06 CSS to app.css | ✓ component inventory |
| D-07 JS inline | ✓ no static/js |
| D-08 password toggles | ✓ reuse phase 33 |
| D-09 autocomplete + hint | ✓ accessibility + copy tables |
| D-10 CTAs sin emojis | ✓ copy table |
| D-11 confirm() delete | ✓ a11y + copy |
| D-12 Volver sin flecha | ✓ |
| D-13 disabled field class | ✓ `.form-control--disabled` |
| D-16 modal deferred | ✓ not in scope |

---

*Phase: 34-profile*
*Generated: 2026-05-28*
