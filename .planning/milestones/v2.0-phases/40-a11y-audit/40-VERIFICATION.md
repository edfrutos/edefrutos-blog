# Phase 40: A11y Audit — Verification

**Status:** Complete  
**Date:** 2026-05-29  
**Requirement:** A11Y-01 (WCAG 2.2 AA cross-superficies v2.0)

## Scope

### In scope (fases 32–39)

| Grupo | Templates / assets |
|-------|-------------------|
| Base | `templates/base.html`, `static/js/app.js`, `static/css/app.css` |
| Auth | `login`, `register`, `forgot_password`, `reset_password`, `pending` |
| Profile | `auth/profile.html` |
| Admin | `dashboard`, `post_form`, `users`, `user_edit`, `export` + `admin-export.js` |
| Public | `index`, `blog`, `post_detail`, `contact`, `error`, `errors/rate_limit` |

### Out of scope

- `templates/email/*` (inline styles requeridos por clientes email)
- `templates/info.html` (no migrado v2.0)
- EasyMDE toolbar internals (solo wrapper/modal fase 36)

## WCAG 2.2 AA checklist

| Criterio | Auth | Admin | Public | Base | Notas |
|----------|------|-------|--------|------|-------|
| Contraste texto (4.5:1 body) | Pass | Pass | Pass | Pass | Tokens `--ink-body` / `--ink-muted` en fondos `--bg`/`--card` |
| Focus-visible controles | Pass | Pass | Pass | Pass | 19 reglas `:focus-visible` en app.css; export summary añadido 40-02 |
| Targets ≥44px | Pass | Pass | Pass | Pass | `.btn`, nav, pagination documentados en DESIGN.md |
| Skip link → main | Pass | Pass | Pass | Pass | `.skip-link` → `#main-content` |
| Landmarks nav/main/footer | Pass | Pass | Pass | Pass | `nav aria-label`, `main`, `footer role="contentinfo"` |
| Form labels / describedby | Pass | Pass | Pass | — | Auth autocomplete; contact honeypot `.visually-hidden`; export `aria-describedby` |
| Keyboard nav toggle/modal | Pass | Pass | — | Pass | app.js nav + info modal; img-pos modal fase 36 |
| Flash alerts | Pass | Pass | Pass | Pass | `role="alert"` en base |
| prefers-reduced-motion | Pass | Pass | Pass | Pass | `@media (prefers-reduced-motion: reduce)` línea ~1864 |
| SEO meta/JSON-LD intacto | — | — | Pass | — | Tests `test_post_meta.py` sin regresión |

## Findings register

| ID | Sev. | Archivo | WCAG / issue | Status | Fix |
|----|------|---------|--------------|--------|-----|
| A11Y-EXP-01 | Major | app.css | 2.4.7 Focus — export summary | **Fixed** | 40-02: `summary:focus-visible` |
| A11Y-EXP-02 | Major | admin-export.js | 2.1.1 Keyboard — Enter envía form disabled | **Fixed** | 40-03: `preventDefault` |
| A11Y-EXP-03 | Minor | admin-export.js | 2.2.1 Timing — timeouts apilados | **Fixed** | 40-03: `clearTimeout` |
| A11Y-EXP-04 | Minor | export.html | 3.3.2 Labels — submit sin contexto SR | **Fixed** | 40-03: `aria-describedby` + `id` warning |
| A11Y-EXP-05 | Info | base.html | 1.1.1 Avatar img alt="" en botón con aria-label | **Won't fix** | Patrón correcto: nombre en `aria-label` del button |
| A11Y-EXP-06 | Minor | base.html | 1.3.1 Landmarks — footer | **Fixed** | 40-03: `role="contentinfo"` |
| A11Y-INFO-01 | Info | info.html | Inline styles + emojis | **Out of scope** | No ruta v2.0 |

## Automated evidence

```text
rg 'style=' templates/ --glob '*.html' | rg -v 'email/'  → solo info.html (out of scope)
rg -c ':focus-visible' static/css/app.css               → 20 (post 40-02)
pytest tests/unit/views/test_a11y_regression.py         → pass
pytest tests/unit/ --ignore=e2e --ignore=benchmarks     → pass
pytest tests/e2e/                                     → pass (si browsers instalados)
```

## Manual smoke (optional)

| URL | Check |
|-----|-------|
| `/blog` | Tab a skip link; focus visible en nav y cards |
| `/contacto` | Labels + hint; honeypot no focusable |
| `/auth/login` | Password toggle aria-pressed |
| `/admin/export` | Fieldset radios; summary focus; empty warning + describedby |

---
*Phase 40 verification — milestone v2.0 closure*
