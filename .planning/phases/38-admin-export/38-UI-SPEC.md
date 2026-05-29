---
phase: 38
slug: admin-export
status: approved
shadcn_initialized: false
preset: none
created: 2026-05-29
reviewed_at: 2026-05-29
---

# Phase 38 — UI Design Contract

> Contrato visual e interacción para `admin/export.html`. Extiende fases 32–37. Fuente: 38-CONTEXT.md.

---

## Design System

| Property | Value |
|----------|-------|
| Tool | none (Flask/Jinja + CSS custom) |
| Preset | not applicable |
| Component library | Reutiliza `.admin-stats*`, `.profile-section-title`, `.form-group`, `.btn*`; nuevas clases `.export-*`, `.admin-export-warning` en `app.css` |
| Icon library | none — texto solo |
| Font | System stack (hereda fase 32) |

**Registro:** product admin. **Pantalla única:** `export.html`. **JS externo:** `static/js/admin-export.js`.

---

## Spacing Scale

Hereda tokens fase 32 (`--space-*`, `--radius-*`).

| Token | Usage fase 38 |
|-------|----------------|
| `--space-xs` (4px) | Gap entre preview filename y meta text |
| `--space-sm` (8px) | Gap entre radio cards; form actions flex gap |
| `--space-md` (16px) | Export option padding; instructions padding; warning padding |
| `--space-lg` (24px) | `.export-options` stack gap; section margins |
| `--space-xl` (32px) | Margin below stats row |

**Layout breakpoints:**

| Breakpoint | Rule |
|------------|------|
| ≥1024px | `.admin-stats--3` → 3 columns |
| 640–1023px | `.admin-stats--3` → 2 columns |
| `<640px` | `.admin-stats--3` → 1 column |

**Exceptions:**

| Value | Reason |
|-------|--------|
| 44px min-height | WCAG — submit, Cancelar, Volver al panel |
| Monospace on `#site_url` | Permalink readability — `font-family: monospace` via class `.form-control--mono`, not inline |

---

## Typography

Hereda escala fase 32 — **2 weights:** 400, 600. **4 roles:**

| Role | Size | Weight | Line Height | CSS hook |
|------|------|--------|-------------|----------|
| Label | 14px (0.875em) | 600 | 1.4 | `.admin-stat-card__label`, `.export-option strong`, `.export-instructions summary`, `.profile-section-title` |
| Body | 16px (1em) | 400 | 1.7 | Form inputs, instructions list, warning text |
| Heading | 20px (1.25em) | 600 | 1.35 | `.admin-page-header__title` |
| Stat value | 28px (1.75em) | 600 | 1.2 | `.admin-stat-card__value` |

**Hints:** `.export-option__hint`, `.form-hint` — Label size at weight 400, muted.

**Preview filename:** `.export-preview__filename` — Label weight 600, `color: var(--primary)`; monospace.

**Subtitle:** `.admin-page-header__subtitle` — 14px/400 muted (existente).

---

## Color

Hereda 60/30/10 fase 32.

| Role | Token | Usage fase 38 |
|------|-------|----------------|
| Dominant (60%) | `--light` | Page background |
| Secondary (30%) | `--surface` | Stat cards, form card, export preview fill |
| Accent (10%) | `--primary` | Selected radio card border, filename preview, focus rings, primary submit |
| Destructive | `--error` | No aplica fase 38 — sin acciones destructivas |
| Warning | `--warning-bg/border/text` | `.admin-export-warning`, `.export-instructions__note` emphasis |

**Accent reserved for (exhaustive):**

- Primary submit **Descargar XML para WordPress**
- Selected export option border (`.export-option--selected`)
- Filename preview text (`.export-preview__filename`)
- Focus rings on radios, inputs, buttons, details summary
- Outline buttons (Volver al panel, Cancelar)
- **Not** accent: stat card values (neutral `--dark`), unselected option borders (`--border`), warning banner fills (warning tokens)

**Selected radio card:** border `var(--primary)`; background `rgba(47, 79, 111, 0.05)` or equivalent using `--primary` at low opacity — **via CSS class only**, never inline `style` from JS.

---

## Visual Hierarchy

### Export page (`export.html`)

1. **Focal point:** **Exportar a WordPress** title + primary **Descargar XML para WordPress**
2. **Secondary:** stat cards row (3 metrics)
3. **Tertiary:** export options radio cards + site fields
4. **Quaternary:** filename preview → import instructions (details) → warning banner (if empty) → action row

**Layout stack:**

```
page_header (title + WXR subtitle | Volver al panel)
└── .admin-stats.admin-stats--3 [3 stat cards: total, published, drafts]
└── .card
    ├── h2.profile-section-title — Opciones de exportación
    └── form#exportForm (GET → admin.export_download)
        ├── .form-group > .export-options [3 × .export-option]
        ├── .form-group — site_url + .form-hint
        ├── .form-group — site_title
        ├── .export-preview (#filename-preview + format meta)
        ├── details.export-instructions
        ├── .admin-export-warning (if total == 0)
        └── .export-form-actions [submit + Cancelar]
└── <script defer src="admin-export.js">
```

---

## Component Inventory (Phase 38)

New CSS section: `/* Admin Export */` in `app.css` after `/* Admin Users */`.

### Stats grid (3 columns)

Reutiliza `.admin-stats` + `.admin-stat-card*`. Modifier for 3 cards (export has no 4th pending-users card):

```css
.admin-stats--3 {
    grid-template-columns: repeat(3, 1fr);
}

@media (max-width: 1023px) {
    .admin-stats--3 {
        grid-template-columns: repeat(2, 1fr);
    }
}

@media (max-width: 639px) {
    .admin-stats--3 {
        grid-template-columns: 1fr;
    }
}
```

Stat values use neutral `--dark` (not per-card semantic colors from legacy inline styles).

### Export options (radio cards)

```css
.export-options {
    display: flex;
    flex-direction: column;
    gap: var(--space-sm);
    margin-top: var(--space-sm);
}

.export-option {
    display: flex;
    align-items: flex-start;
    gap: var(--space-sm);
    padding: var(--space-md);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    cursor: pointer;
    font-weight: 400;
    transition: border-color 0.2s, background-color 0.2s;
}

.export-option input[type="radio"] {
    width: auto;
    margin-top: 0.2em;
    accent-color: var(--primary);
    flex-shrink: 0;
}

.export-option__hint {
    display: block;
    font-size: 0.875em;
    color: var(--text-muted);
    font-weight: 400;
    line-height: 1.4;
    margin-top: var(--space-xs);
}

.export-option--selected {
    border-color: var(--primary);
    background: rgba(47, 79, 111, 0.05);
}

/* CSS-only fallback if JS fails */
.export-option:has(input:checked) {
    border-color: var(--primary);
    background: rgba(47, 79, 111, 0.05);
}
```

JS contract (primary): toggle `.export-option--selected` on change — D-06. Do not set inline `style` from JS.

### Form hints and mono input

```css
.form-hint {
    font-size: 0.875em;
    color: var(--text-muted);
    margin-top: var(--space-xs);
    line-height: 1.4;
}

.form-control--mono {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}
```

### Filename preview

```css
.export-preview {
    background: var(--light);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: var(--space-md);
    margin-bottom: var(--space-lg);
    font-size: 0.875em;
    line-height: 1.5;
}

.export-preview__filename {
    color: var(--primary);
    font-weight: 600;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    margin-left: var(--space-sm);
}

.export-preview__meta {
    color: var(--text-muted);
    margin-left: var(--space-sm);
}
```

### Import instructions (native details)

```css
.export-instructions {
    margin-bottom: var(--space-lg);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: var(--space-md);
}

.export-instructions summary {
    cursor: pointer;
    font-weight: 600;
    color: var(--dark);
}

.export-instructions ol {
    margin: var(--space-md) 0 0 var(--space-lg);
    line-height: 2;
}

.export-instructions__note {
    font-size: 0.875em;
    color: var(--warning-text);
    margin-top: var(--space-sm);
    line-height: 1.5;
}
```

### Empty guard warning

Pattern aligned with `.admin-user-self-warning` but page-level banner:

```css
.admin-export-warning {
    background: var(--warning-bg);
    border: 1px solid var(--warning-border);
    border-radius: var(--radius-md);
    padding: var(--space-md);
    margin-bottom: var(--space-lg);
    font-size: 0.875em;
    color: var(--warning-text);
    line-height: 1.5;
}
```

**Not** `empty_state` macro — form remains visible but inactive (D-19).

### Form actions

```css
.export-form-actions {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-sm);
    align-items: center;
}
```

Submit disabled: native `disabled` attribute when `total == 0` — styled by existing `.btn:disabled` (D-13). Optional class `.btn--disabled` only if needed for non-native cases; prefer `disabled`.

### JavaScript (`static/js/admin-export.js`)

| Behavior | Contract |
|----------|----------|
| Init | On `DOMContentLoaded`: bind filter radios, set initial `.export-option--selected`, call `updatePreview()` |
| Radio highlight | On `change`: remove `.export-option--selected` from all `.export-option`; add to checked option's label |
| Filename preview | Update `#filename-preview` text to `wordpress-export-{YYYYMMDD-HHMM}.xml` (client-side approximation; server sets real timestamp) |
| Form submit | On `#exportForm` submit: disable submit button, set text **Generando…**, `aria-busy="true"` on button (or form) |
| Timeout reset | After **30s**, re-enable button, restore **Descargar XML para WordPress**, remove `aria-busy` |
| No inline script | Zero `<script>` blocks in template (D-16) |

Load: `<script src="{{ url_for('static', filename='js/admin-export.js') }}" defer></script>` at end of `{% block content %}` (D-15).

### Reused from prior phases

| Class / macro | Usage |
|---------------|-------|
| `page_header` | Title + subtitle + Volver al panel |
| `.admin-stats`, `.admin-stat-card*` | 3 metric cards |
| `.profile-section-title` | Opciones de exportación |
| `.form-group`, `.card`, `.btn`, `.text-muted` | Form layout |
| `.btn:disabled` | Empty guard + loading state |

### Template structure

```jinja
{% extends "base.html" %}
{% from 'macros/ui.html' import page_header %}

{% block title %}Admin — Exportar a WordPress{% endblock %}

{% block content %}

{% set subtitle = 'Genera un fichero .xml en formato WXR 1.2 listo para importar en WordPress → Herramientas → Importar → WordPress.' %}

{% call page_header('Exportar a WordPress', subtitle) %}
<a href="{{ url_for('admin.dashboard') }}" class="btn btn-outline btn-sm">Volver al panel</a>
{% endcall %}

<div class="admin-stats admin-stats--3">
    <dl class="admin-stat-card" aria-label="Total posts">
        <dt class="admin-stat-card__label">Total posts</dt>
        <dd class="admin-stat-card__value">{{ total }}</dd>
    </dl>
    <dl class="admin-stat-card" aria-label="Publicados">
        <dt class="admin-stat-card__label">Publicados</dt>
        <dd class="admin-stat-card__value">{{ published }}</dd>
    </dl>
    <dl class="admin-stat-card" aria-label="Borradores">
        <dt class="admin-stat-card__label">Borradores</dt>
        <dd class="admin-stat-card__value">{{ drafts }}</dd>
    </dl>
</div>

<div class="card">
    <h2 class="profile-section-title">Opciones de exportación</h2>
    <form method="GET" action="{{ url_for('admin.export_download') }}" id="exportForm">
        {# .export-options with 3 .export-option labels #}
        {# site_url, site_title fields #}
        {# .export-preview #}
        {# details.export-instructions #}
        {% if total == 0 %}
        <div class="admin-export-warning" role="status">
            No hay posts en el blog todavía. Crea al menos uno antes de exportar.
        </div>
        {% endif %}
        <div class="export-form-actions">
            <button type="submit" class="btn btn-primary" id="exportSubmit"
                    {% if total == 0 %}disabled{% endif %}>
                Descargar XML para WordPress
            </button>
            <a href="{{ url_for('admin.dashboard') }}" class="btn btn-outline">Cancelar</a>
        </div>
    </form>
</div>

<script src="{{ url_for('static', filename='js/admin-export.js') }}" defer></script>
{% endblock %}
```

**Remove:** legacy header «← Posts», all `style=` attributes, emojis ⬇ ⚠️, inline `<script>` block, `onchange`/`onload` inline handlers.

---

## Copywriting Contract

| Element | Copy |
|---------|------|
| Page title | **Exportar a WordPress** |
| Subtitle | **Genera un fichero .xml en formato WXR 1.2 listo para importar en WordPress → Herramientas → Importar → WordPress.** |
| Header action | **Volver al panel** |
| Stat: Total | **Total posts** |
| Stat: Published | **Publicados** |
| Stat: Drafts | **Borradores** |
| Section heading | **Opciones de exportación** |
| Filter label | **¿Qué posts exportar?** |
| Radio 1 title | **Solo publicados** |
| Radio 1 hint | `{published} post(s) · Recomendado para migración de contenido activo` |
| Radio 2 title | **Todos (publicados + borradores)** |
| Radio 2 hint | `{total} post(s) · Copia de seguridad completa` |
| Radio 3 title | **Solo borradores** |
| Radio 3 hint | `{drafts} borrador(es)` |
| site_url label | **URL del sitio WordPress de destino** + muted *(se incrusta en el XML)* |
| site_url hint | **WordPress la usa para reconstruir los permalinks. Puedes cambiarla después de importar.** |
| site_url placeholder | `https://miblog.com` |
| site_title label | **Título del sitio** |
| site_title placeholder | `Mi blog personal` |
| Preview lead | **Fichero que se generará:** |
| Preview meta | **Formato WXR 1.2 · UTF-8 · Compatible con WordPress 4.x – 6.x** |
| Details summary | **¿Cómo importar en WordPress?** |
| Instructions note | **El contenido se convierte de Markdown a HTML automáticamente. Las imágenes externas se mantienen como URLs; las imágenes locales deberán subirse manualmente al WordPress de destino.** |
| Empty warning | **No hay posts en el blog todavía. Crea al menos uno antes de exportar.** |
| Primary CTA | **Descargar XML para WordPress** |
| Loading CTA | **Generando…** |
| Secondary CTA | **Cancelar** |

**Prohibido:** emojis (⬇ ⚠️), flechas decorativas (← Posts), CTAs genéricos (Submit, OK), macro `empty_state` en esta pantalla.

**Destructive actions:** ninguna en fase 38.

---

## Accessibility Contract (WCAG 2.2 AA)

| Pattern | Requirement |
|---------|-------------|
| Page heading | Single `<h1>` via `page_header` |
| Section heading | `<h2 class="profile-section-title">` inside card |
| Stat cards | `<dl>` with `aria-label` per card (match dashboard pattern) |
| Radio group | Fieldset + `<legend>` for «¿Qué posts exportar?» OR explicit `role="radiogroup"` + `aria-labelledby` on `.export-options` |
| Radio labels | Native `<label class="export-option">` wrapping input — full card clickable |
| Selected state | Visual via `.export-option--selected`; not color-only — border + background change |
| Form inputs | `<label for="site_url">`, `<label for="site_title">` |
| Preview | `#filename-preview` readable; preview block not aria-live unless executor adds `aria-live="polite"` on filter change — optional discretion |
| Details | Native `<details>/<summary>` — keyboard accessible; summary has `:focus-visible` |
| Empty warning | `role="status"` on `.admin-export-warning` |
| Submit disabled | Native `disabled` when `total == 0`; loading uses `aria-busy="true"` on button during generation |
| Focus | `:focus-visible` on radios, inputs, buttons, summary, Cancelar link |
| Target size | Buttons min 44px height (existing `.btn`) |

---

## Screen Migration Checklist

| Item | Remove `style=` | Remove emoji | New CSS | admin-stats | external JS | a11y |
|------|-----------------|--------------|---------|-------------|-------------|------|
| export.html | required (~25) | ⬇ ⚠️ | required | required (3 cards) | required | required |

**Remove:** inline `<script>`, `onchange="updatePreview()"`, legacy header link «← Posts», colored stat values via inline styles.

**Keep unchanged:** GET form action `admin.export_download`, query params `filter`, `site_url`, `site_title`; backend vars `total`, `published`, `drafts`.

---

## Implementation Waves (D-23)

| Wave | Deliverables |
|------|--------------|
| Wave 1 | CSS section `/* Admin Export */` in `app.css`; `admin-export.js` stub if needed |
| Wave 2 | `export.html` migration; full `admin-export.js`; `test_admin_export_template.py` |

---

## Registry Safety

| Registry | Blocks Used | Safety Gate |
|----------|-------------|-------------|
| none | — | not applicable |

Proyecto Flask/Jinja — sin `components.json`.

---

## Checker Sign-Off

- [x] Dimension 1 Copywriting: PASS
- [x] Dimension 2 Visuals: PASS
- [x] Dimension 3 Color: PASS
- [x] Dimension 4 Typography: PASS
- [x] Dimension 5 Spacing: PASS
- [x] Dimension 6 Registry Safety: PASS

**Approval:** approved 2026-05-29

---

## Compliance (38-CONTEXT.md)

| Decision | UI-SPEC |
|----------|---------|
| D-01 page_header + subtitle | ✓ template structure |
| D-02 Volver al panel | ✓ copy table |
| D-03 admin-stats 3 cards | ✓ `.admin-stats--3` |
| D-04 `.export-options` | ✓ component inventory |
| D-05 `.export-option` + hints | ✓ |
| D-06 `.export-option--selected` JS | ✓ JS contract |
| D-07 `:has()` CSS fallback | ✓ |
| D-08 `.profile-section-title` | ✓ |
| D-09 fields + `.form-hint` | ✓ |
| D-10 `.export-preview` | ✓ |
| D-11 loading Generando… + aria-busy | ✓ |
| D-12 30s timeout reset | ✓ JS contract |
| D-13 disabled without inline opacity | ✓ native `disabled` + `.btn:disabled` |
| D-14 external admin-export.js | ✓ |
| D-15 defer script tag | ✓ |
| D-16 zero inline script | ✓ |
| D-17 details `.export-instructions` | ✓ |
| D-18 `.export-instructions__note` no emoji | ✓ |
| D-19 `.admin-export-warning` not empty_state | ✓ |
| D-20 primary CTA copy | ✓ |
| D-21 Cancelar | ✓ |
| D-22 remove ← Posts | ✓ checklist |
| D-23 2-wave plans | ✓ implementation waves |
| D-24 tests | ✓ noted |
| D-25 no backend changes | ✓ scope |
| D-26 no real progress bar | ✓ button loading only |

---

*Phase: 38-admin-export*
*Generated: 2026-05-29*
