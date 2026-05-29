# Phase 40: A11y Audit — Patterns

**Mapped:** 2026-05-29

## Closest analogs

| Work | Closest existing | Location |
|------|------------------|----------|
| Template a11y asserts | `test_auth_templates.py` | `tests/unit/views/` |
| Admin surface asserts | `test_admin_export_template.py`, `test_admin_users_template.py` | idem |
| Public SEO+a11y | `test_post_meta.py`, phase 39 plans | templates públicos |
| Focus/target CSS | `:focus-visible` en `app.css` | `static/css/app.css` |
| Client a11y JS | `app.js` nav/modal; `admin-export.js` | `static/js/` |

## Conventions to follow

- Solo CSS + templates + JS estático (sin views/models)
- Fixes mínimos alineados a contratos `*-UI-SPEC.md` Accessibility
- Cada fix con test o entrada en VERIFICATION.md con evidencia
- Docstrings/comentarios en español si se añade código

## Integration points

```
40-VERIFICATION.md  ← checklist por ruta (audit 40-01)
app.css             ← focus-visible, contraste (40-02)
templates/*.html    ← landmarks, aria, labels (40-03)
static/js/*.js      ← export guards, focus trap (40-03)
tests/unit/views/   ← nuevos asserts a11y (40-03)
tests/e2e/          ← regresión Playwright (40-03)
```
