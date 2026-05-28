---
phase: 36
slug: admin-post-form
status: approved
shadcn_initialized: false
preset: none
created: 2026-05-28
reviewed_at: 2026-05-28
---

# Phase 36 — UI Design Contract

> Contrato visual e interacción para `admin/post_form.html`. Extiende fases 32–35. Fuente: 36-CONTEXT.md.

---

## Design System

| Property | Value |
|----------|-------|
| Tool | none (hereda fase 32) |
| Component library | `.post-form*`, `.post-form__img-help`, `.img-pos-modal*`, `.EasyMDEContainer` overrides en `app.css` |
| Icon library | Font Awesome 6.5.1 CDN — **solo toolbar EasyMDE** (fa-upload, fa-image); sin emojis fallback |
| Font | System stack (hereda DESIGN.md); CodeMirror mono stack en editor |

**Registro:** product admin. **Pantalla única:** `post_form.html` (crear + editar post).

**CDN (permanecen en template):**
- `easymde.min.css` / `easymde.min.js`
- `@fortawesome/fontawesome-free@6.5.1/css/all.min.css`

---

## Spacing Scale

Hereda tokens fase 32 (`--space-*`, `--radius-*`).

| Token | Usage fase 36 |
|-------|----------------|
| `--space-xs` (4px) | img-help code padding; modal title margin |
| `--space-sm` (8px) | Gap footer acciones; modal option grid gap (mobile) |
| `--space-md` (16px) | Card padding interno; modal dialog padding; img-help padding |
| `--space-lg` (24px) | Gap entre secciones form (`.post-form__section + .post-form__section`) |
| `--space-xl` (32px) | Margin below page header |

**Layout breakpoints:**

| Breakpoint | Rule |
|------------|------|
| ≥640px | Modal option grid 2 columns |
| `<640px` | Modal option grid 1 column; footer acciones stack |

**Exceptions:**

| Value | Reason |
|-------|--------|
| 420px min-height | EasyMDE editor — functional minimum (existing) |
| 44px min-height | WCAG — modal options, footer buttons |
| z-index 1000 | Modal overlay — align with existing `.modal` in app.css |

---

## Typography

Hereda escala fase 32 — **2 weights:** 400, 600. **4 roles:**

| Role | Size | Weight | Line Height | CSS hook |
|------|------|--------|-------------|----------|
| Label | 14px (0.875em) | 600 | 1.4 | form labels, modal option title, img-help summary |
| Body | 16px (1em) | 400 | 1.7 | inputs, modal lead, img-help body |
| Heading | 20px (1.25em) | 600 | 1.35 | `.admin-page-header__title`, `.img-pos-modal__title` |
| Meta | 14px (0.875em) | 400 | 1.4 | `.post-form__meta`, `.img-pos-modal__option-desc` |

**Single editor exception:** CodeMirror `font-size: 0.95em` inside `.EasyMDEContainer` only — not a page-level type role.

---

## Color

Hereda 60/30/10 fase 32.

| Role | Token | Usage fase 36 |
|------|-------|----------------|
| Dominant (60%) | `--light` | Page background |
| Secondary (30%) | `--surface` | Form cards, modal dialog, editor preview |
| Accent (10%) | `--primary` | Focus rings, modal option hover border, img-help accent text |
| Info | `--info` tones | img-help background/border (semantic info, not accent) |
| Destructive | `--error` | N/A en esta pantalla |

**Accent reserved for (exhaustive):**

- Focus rings on inputs, modal options, toolbar buttons
- Modal option hover: `border-color: var(--primary)` + `box-shadow: 0 0 0 2px var(--primary-focus)`
- img-help link-style emphasis (if any)
- **Not** accent: Guardar borrador (`.btn-warning`), Publicar (`.btn-success`), Cancelar (`.btn-outline`)

**img-help:** background `#f0f9ff` → tokenize as `var(--info-bg, #f0f9ff)` + border `var(--info-border, #bae6fd)` or reuse existing info palette if defined; text `#0369a1` → `var(--info-text, #0369a1)`.

**Modal overlay:** `var(--overlay)` (existing).

---

## Visual Hierarchy

### Post form page

1. **Focal point:** page header **Nuevo post** / **Editar post** + editor EasyMDE
2. **Secondary:** metadata card (título, resumen, etiquetas)
3. **Tertiary:** footer acciones (Cancelar, Guardar borrador, Publicar)
4. **Quaternary:** img-help (colapsable), modal posición imagen (transient)

**Layout stack:**

```
page_header (title | Volver)
└── form#postForm
    ├── .post-form__section.card — metadata (title, summary, tags)
    ├── .post-form__section.card — content
    │   ├── label + textarea#content (EasyMDE)
    │   └── details.post-form__img-help — ayuda imágenes
    └── .post-form__section.card — footer
        ├── .post-form__meta (slug hint | updated_at)
        └── .post-form__actions (Cancelar | Guardar borrador | Publicar)
└── #imgPosModal.img-pos-modal (static, hidden until .is-open)
```

---

## Component Inventory (Phase 36)

New CSS sections in `app.css` after `/* Admin Dashboard */`:

### Post form layout

```css
.post-form__section {
    margin-bottom: var(--space-lg);
}

.post-form__section .form-group:last-child {
    margin-bottom: 0;
}

.post-form__meta {
    font-size: 0.875em;
    color: var(--text-muted);
}

.post-form__actions {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-sm);
    justify-content: flex-end;
}

.post-form__footer {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: var(--space-md);
}

@media (max-width: 639px) {
    .post-form__footer {
        flex-direction: column;
        align-items: stretch;
    }

    .post-form__actions {
        justify-content: stretch;
    }

    .post-form__actions .btn {
        flex: 1 1 auto;
    }
}
```

### Image help (collapsible)

```css
.post-form__img-help {
    margin-top: var(--space-md);
    background: var(--info-bg, #f0f9ff);
    border: 1px solid var(--info-border, #bae6fd);
    border-radius: var(--radius-md);
    padding: var(--space-md);
    font-size: 0.875em;
    color: var(--info-text, #0369a1);
}

.post-form__img-help summary {
    cursor: pointer;
    font-weight: 600;
    color: var(--info-text, #0369a1);
}

.post-form__img-help code {
    background: #e0f2fe;
    padding: var(--space-xs) var(--space-sm);
    border-radius: var(--radius-sm, 4px);
    font-family: monospace;
}
```

Use native `<details><summary>Ayuda: imágenes y maquetación</summary>` — collapsed by default.

### Image position modal (static HTML)

```css
.img-pos-modal {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 1000;
    align-items: center;
    justify-content: center;
    padding: var(--space-md);
}

.img-pos-modal.is-open {
    display: flex;
}

.img-pos-modal__backdrop {
    position: absolute;
    inset: 0;
    background: var(--overlay);
}

.img-pos-modal__dialog {
    position: relative;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: var(--space-lg) var(--space-xl);
    max-width: 420px;
    width: 100%;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
}

.img-pos-modal__title {
    font-size: 1.25em;
    font-weight: 600;
    line-height: 1.35;
    color: var(--dark);
    margin: 0 0 var(--space-xs);
}

.img-pos-modal__lead {
    font-size: 0.875em;
    color: var(--text-muted);
    margin: 0 0 var(--space-lg);
}

.img-pos-modal__grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: var(--space-sm);
    margin-bottom: var(--space-lg);
}

@media (max-width: 639px) {
    .img-pos-modal__grid {
        grid-template-columns: 1fr;
    }
}

.img-pos-modal__option {
    border: 2px solid var(--border);
    border-radius: var(--radius-md);
    padding: var(--space-md) var(--space-sm);
    background: var(--surface);
    cursor: pointer;
    text-align: left;
    font-family: inherit;
    transition: border-color 0.15s, background 0.15s, box-shadow 0.15s;
}

.img-pos-modal__option:hover,
.img-pos-modal__option:focus-visible {
    border-color: var(--primary);
    background: #f0f4ff;
    box-shadow: 0 0 0 2px var(--primary-focus);
    outline: none;
}

.img-pos-modal__option-label {
    display: block;
    font-weight: 600;
    font-size: 0.875em;
    line-height: 1.4;
    color: var(--dark);
}

.img-pos-modal__option-desc {
    display: block;
    font-size: 0.875em;
    line-height: 1.4;
    color: var(--text-muted);
    margin-top: var(--space-xs);
}

.img-pos-modal__footer {
    text-align: right;
}
```

**JS contract:** `showImagePositionModal(path, alt)` sets `#imgPosAlt` text, adds `.is-open` to `#imgPosModal`. Close: remove `.is-open`, Cancel click, Escape, or after position selected. **No** `createElement`, **no** `innerHTML`, **no** inline styles.

### EasyMDE overrides (move from template `<style>`)

Move verbatim to `/* EasyMDE */` section — preserve selectors for:
- `.EasyMDEContainer`, `.CodeMirror`, `.editor-toolbar`, `.editor-preview*`
- Image float classes `.left`, `.right`, `.center`, `.full` on `.editor-preview`, `.editor-preview-side`, `.post-content`
- `:has()` float clear rules

**Remove** emoji fallback rules:
```css
/* DELETE — prohibited */
.editor-toolbar .fa-upload:before  { content: "📤"; }
.editor-toolbar .fa-image:before   { content: "🖼"; }
```

Keep Font Awesome classes on toolbar buttons; rely on CDN + `title` attributes for a11y.

### Reused from prior phases

| Class / macro | Usage |
|---------------|-------|
| `page_header` | Title Nuevo post / Editar post + Volver |
| `.card`, `.form-group`, `.btn-*` | Form structure |
| `.text-muted` | Optional hints in labels |

### Template structure

```jinja
{% from 'macros/ui.html' import page_header %}

{% call page_header('Editar post' if post else 'Nuevo post') %}
<a href="{{ url_for('admin.dashboard') }}" class="btn btn-outline btn-sm">Volver</a>
{% endcall %}

<form method="POST" id="postForm" class="post-form">
  ...
</form>

<div id="imgPosModal" class="img-pos-modal" role="dialog" aria-modal="true"
     aria-labelledby="imgPosModalTitle" aria-hidden="true">
  <div class="img-pos-modal__backdrop" data-dismiss="img-pos"></div>
  <div class="img-pos-modal__dialog">
    <h2 id="imgPosModalTitle" class="img-pos-modal__title">Posición de la imagen</h2>
    <p class="img-pos-modal__lead">Elige cómo colocar <strong id="imgPosAlt"></strong> en el artículo:</p>
    <div class="img-pos-modal__grid">
      <button type="button" class="img-pos-modal__option" data-pos="none">...</button>
      <!-- center, left, right, full -->
    </div>
    <div class="img-pos-modal__footer">
      <button type="button" id="imgPosCancel" class="btn btn-outline btn-sm">Cancelar</button>
    </div>
  </div>
</div>
```

---

## Copywriting Contract

| Element | Copy |
|---------|------|
| Page title (new) | **Nuevo post** |
| Page title (edit) | **Editar post** |
| Header action | **Volver** (sin flecha ←) |
| Label title | **Título *** |
| Label summary | **Resumen** + hint *(opcional — aparece en el listado)* |
| Label tags | **Etiquetas** + hint *(separadas por comas)* |
| Label content | **Contenido *** + hint *(Markdown con vista previa en tiempo real)* |
| img-help summary | **Ayuda: imágenes y maquetación** |
| img-help upload | **Subir desde tu equipo** — botón subir en la barra del editor |
| img-help URL | **Insertar por URL** — botón imagen en la barra del editor |
| Meta (new) | El slug se generará automáticamente desde el título. |
| Meta (edit) | Última actualización: {fecha} |
| Cancel | **Cancelar** |
| Save draft | **Guardar borrador** |
| Publish (new) | **Publicar** |
| Publish (edit published) | **Actualizar y publicar** |
| Publish (edit draft) | **Publicar** |
| Modal title | **Posición de la imagen** |
| Modal lead | Elige cómo colocar **{alt}** en el artículo: |
| Modal option: none | **Sin clase** — Centrada por defecto, sin clase CSS |
| Modal option: center | **Centrada** — Centrada, 80% de ancho |
| Modal option: left | **Izquierda** — Flota a la izquierda, texto a la derecha |
| Modal option: right | **Derecha** — Flota a la derecha, texto a la izquierda |
| Modal option: full | **Ancho completo** — Ocupa todo el ancho del artículo |
| Modal cancel | **Cancelar** |
| Upload placeholder | Subiendo imagen... (in editor markdown only) |
| Toolbar upload title | Subir imagen desde tu equipo (JPG, PNG, GIF, WEBP · máx 5MB) |
| Toolbar URL title | Insertar imagen por URL externa |

**Prohibido:** Submit, OK, emojis Unicode (💾 🚀 📤 🖼 📐 ⬜ 🎯 ⬅ ➡ ↔), flechas decorativas en CTAs.

---

## Accessibility Contract (WCAG 2.2 AA)

| Pattern | Requirement |
|---------|-------------|
| Page heading | Single `<h1>` via `page_header` |
| Form labels | Explicit `<label for>` on all inputs |
| Required fields | `required` + visible asterisk in label |
| img-help | `<details>/<summary>` — keyboard accessible |
| Modal | `role="dialog"`, `aria-modal="true"`, `aria-labelledby`; toggle `aria-hidden` with `.is-open` |
| Modal focus | On open: focus first option or Cancel; on close: return focus to editor |
| Modal dismiss | Escape, Cancel button, backdrop click (optional via `data-dismiss`) |
| Toolbar | `title` on custom EasyMDE buttons for screen readers |
| Focus | `:focus-visible` on inputs, modal options, footer buttons |
| Color | Draft/Publish buttons use text labels — not color-only |

---

## Screen Migration Checklist

| Item | Remove `style=` | Remove `<style>` block | Remove emoji | New CSS | Static modal | a11y |
|------|-----------------|------------------------|--------------|---------|--------------|------|
| post_form.html | required | required (move to app.css) | required | required | required | required |

**Remove:** inline `onmouseover`/`onmouseout` on modal (replaced by CSS `:hover`).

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

## Compliance (36-CONTEXT.md)

| Decision | UI-SPEC |
|----------|---------|
| D-01 CSS → app.css | ✓ Post Form + EasyMDE sections |
| D-02 no style= static | ✓ checklist |
| D-03 CDN links | ✓ Design System |
| D-04 tokens | ✓ Spacing/Color |
| D-05 page_header | ✓ template structure |
| D-06 static modal + .is-open | ✓ img-pos-modal |
| D-07 JS logic preserved | ✓ JS contract |
| D-08 modal copy | ✓ copy table |
| D-09 Font Awesome | ✓ keep CDN toolbar only |
| D-10 no emoji fallback | ✓ explicit DELETE |
| D-11 action buttons text | ✓ copy table |
| D-12 img-help details | ✓ collapsible |
| D-13 no emojis | ✓ prohibited list |
| D-14 no backend | ✓ scope |
| D-15 no EasyMDE redesign | ✓ skin only |

---

*Phase: 36-admin-post-form*
*Generated: 2026-05-28*
