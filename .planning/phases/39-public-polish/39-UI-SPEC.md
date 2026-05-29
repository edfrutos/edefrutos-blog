---
phase: 39
slug: public-polish
status: approved
shadcn_initialized: false
preset: none
created: 2026-05-29
reviewed_at: 2026-05-29
---

# Phase 39 — UI Design Contract

> Contrato visual e interacción para superficies públicas brand-aligned. Extiende fase 32 (UI-SPEC 32). Fuente: 39-CONTEXT.md.

---

## Design System

| Property | Value |
|----------|-------|
| Tool | none (hereda fase 32) |
| Component library | `.post-card-*`, `.article-*`, `.home-hero`, `.empty-state`, `.pagination` + nuevas `.public-*` mínimas |
| Icon library | none — `.empty-state__icon` con código numérico o guión, sin emojis |
| Font | System stack (hereda DESIGN.md) |

**Registro:** brand. **Pantallas:** index, blog, post_detail, contact, error, rate_limit.

---

## Spacing Scale

Hereda tokens fase 32 (`--space-*`, `--radius-*`). Sin nuevos tokens salvo max-widths de layout.

| Token / value | Usage fase 39 |
|---------------|----------------|
| `--space-sm` (8px) | Gaps metadatos blog card |
| `--space-md` (16px) | Margins entre bloques card |
| `--space-lg` (24px) | Hero padding vertical |
| `--space-xl` (32px) | Error card margin-top rate_limit |
| `500px` max-width | `.public-error-card` |
| `560px` max-width | `.public-contact-wrap` |

---

## Typography

Hereda escala fase 32. Registro brand = display/headline en hero y títulos públicos.

| Screen | Title role | Secondary |
|--------|------------|-----------|
| index | `.home-hero h1` — clamp display | `.text-muted` lead |
| blog | `.page-title` — Artículos | `.post-title` en cards |
| blog card meta | autor `.post-card__author` prominente | fecha/vistas `.text-muted` 0.82–0.85em |
| post_detail | `.article-header h1` | `.article-meta` |
| contact | `page_header` title | subtitle vía macro |
| error | `.public-error-card__code` en icon box | h1 error + body muted |
| rate_limit | body 16px/400 centrado | sin código HTTP |

**Anti-patterns:** flechas decorativas en CTAs («Leer →», «← Anterior»); emojis en error pages.

---

## Color

Hereda 60/30/10 fase 32. Sin cambios de paleta base.

| Surface | Usage |
|---------|-------|
| `--error` | Título error genérico |
| `--warning-*` / `.text-warning` | Card rate_limit (tono warning, no error) |
| `--text-muted` | Metadatos secundarios, hints |
| `--dark` | Títulos principales |

---

## Visual Hierarchy

| Screen | Focal point | Secondary | Tertiary |
|--------|-------------|-----------|----------|
| index | h1 hero | CTA Ver todos los artículos | — |
| blog listing | post title link | autor | fecha/vistas, tags |
| blog empty | empty_state heading | body copy | CTA admin si aplica |
| post_detail | article h1 | article-meta | footer admin actions |
| contact | form submit | campos | form-hint message min |
| error | código en icon box | mensaje error | CTA Ir al blog |
| rate_limit | mensaje warning | — | — |

---

## Component Inventory (Phase 39)

### New CSS (append section `/* Public */` after `/* Admin & Auth */`)

```css
/* Public — Phase 39 */

.visually-hidden {
    position: absolute;
    width: 1px;
    height: 1px;
    padding: 0;
    margin: -1px;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    white-space: nowrap;
    border: 0;
}

.public-contact-wrap {
    max-width: 560px;
    margin: 0 auto;
}

.public-error-card {
    max-width: 500px;
    margin: 40px auto;
    padding: 60px 20px;
    text-align: center;
}

.public-error-card .empty-state__icon {
    font-size: 1.25rem;
}

.public-error-card__title {
    font-size: 2em;
    color: var(--error);
    margin-bottom: 8px;
}

.public-error-card__message {
    color: var(--text-light);
    margin-bottom: 28px;
}

.public-rate-limit-card {
    max-width: 500px;
    margin: 32px auto 0;
    text-align: center;
    border-color: var(--warning-border, var(--border));
    background: var(--warning-bg, var(--surface));
}

.public-rate-limit-card__message {
    font-size: 16px;
    color: var(--text);
    margin: 0;
}

.form-inline {
    display: inline;
}

.post-card__meta-row {
    margin-bottom: 10px;
}

.post-card__meta-secondary {
    font-size: 0.82em;
}

.post-card__author {
    font-size: 0.85em;
    font-weight: 600;
    color: var(--dark);
}

.post-card__summary {
    margin-bottom: 14px;
}

/* home-hero enhancement — spacing/typography only */
.home-hero {
    padding: var(--space-xl) 0 var(--space-md);
    margin-bottom: var(--space-xl);
}
```

**Extend existing (no duplicate blocks):** `.home-hero` spacing; `.post-card-*` layout unchanged (40/60 split).

### Template changes (summary)

| Template | Key change |
|----------|------------|
| `blog.html` | Remove all `style=`; empty_state macro; CTAs sin flechas; autor prominente |
| `contact.html` | page_header outside card; `.public-contact-wrap`; `.form-hint`; `.visually-hidden` honeypot |
| `error.html` | `.public-error-card`; numeric icon; single CTA «Ir al blog» |
| `errors/rate_limit.html` | `.public-rate-limit-card`; warning tone |
| `post_detail.html` | Remove arrow footer; `.form-inline` toggle |
| `index.html` | Hero CSS-only polish |

### SEO lock (no template edits)

- `{% block meta %}`, `{% block structured_data %}`, `{% block canonical %}` — untouched
- `responsive_image` macro / `<picture>` markup — untouched

---

## Responsive Behavior

| Breakpoint | Behavior |
|------------|----------|
| `<640px` | `.post-card-content` stacks (existing); error/contact cards full width with padding |
| `≥640px` | Blog card 40/60 split; contact/error centered narrow cards |

---

## Accessibility Notes

- Honeypot: `.visually-hidden` + `aria-hidden="true"` (not `display:none` only)
- Error icon box: `aria-hidden="true"` on decorative numeric code
- Pagination: text-only «Anterior» / «Siguiente» (no arrow-only meaning)
- Focus: inherit `.btn:focus-visible` from fase 32

---

## Verification Checklist

- [ ] Zero `style=` in 6 target templates
- [ ] Zero decorative emojis in error.html
- [ ] SEO blocks byte-identical or unmodified
- [ ] Featured images render via responsive_image unchanged
- [ ] Contact honeypot still hidden from sighted users, present in DOM
- [ ] E2E contact tests pass

---

*Phase: 39-public-polish*
*UI contract approved: 2026-05-29*
