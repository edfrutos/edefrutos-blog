# Phase 40: A11y Audit — Research

**Researched:** 2026-05-29
**Status:** Complete

## RESEARCH COMPLETE

## Decision: Audit manual + tests automatizados (sin axe-core nuevo)

**Chosen:** Checklist WCAG 2.2 AA en `40-VERIFICATION.md`, barrido con grep/rg sobre templates v2.0, ampliar tests unitarios de plantillas existentes, suite Playwright E2E existente.

**Rationale:**
- Proyecto Flask+Jinja sin build frontend; tests `test_*_template.py` ya validan hooks a11y por fase.
- No hay `@axe-core/playwright` en requirements — añadir dependencia es scope creep; Lighthouse/axe manual opcional en VERIFICATION.
- Hallazgos conocidos documentados en `38-REVIEW.md` (export focus, submit guard, aria-describedby).

**Alternatives considered:**
- Integrar pa11y/axe CI — útil futuro; fuera de alcance fase 40 (solo CSS+templates).
- Auditar `templates/info.html` y emails — fuera de scope v2.0 (ROADMAP: rutas tocadas 33–39).

## Decision: Superficies en scope

**Chosen:** Rutas/templates migrados en fases 32–39:

| Grupo | Templates / rutas |
|-------|-------------------|
| Base | `base.html`, `app.js` (nav, modal, profile dropdown) |
| Auth | `login`, `register`, `forgot_password`, `reset_password`, `pending` |
| Profile | `auth/profile.html` |
| Admin | `dashboard`, `post_form`, `users`, `user_edit`, `export` + `admin-export.js` |
| Public | `index`, `blog`, `post_detail`, `contact`, `error`, `errors/rate_limit` |

**Out of scope:** `templates/email/*`, `info.html`, EasyMDE toolbar internals (solo wrapper/modal fase 36).

## Decision: Criterios WCAG 2.2 AA priorizados (A11Y-01)

**Chosen pilares para checklist:**

1. **Perceivable:** contraste texto/fondo en tokens brand; `alt` en imágenes de contenido; decorativo `alt=""` + `aria-hidden` donde aplique.
2. **Operable:** skip link → `#main-content`; focus-visible en controles interactivos; targets ≥44px (ya en DESIGN.md); teclado en nav toggle, modal, img-pos modal, export radios.
3. **Understandable:** labels/`aria-describedby` en forms auth/contact/export; mensajes flash `role="alert"`.
4. **Robust:** landmarks (`nav`, `main`, `footer`); estados ARIA en toggles (`aria-expanded`, `aria-pressed`).

## Decision: Remediation split (3 plans)

**Chosen:**
- **40-01:** Inventario + `40-VERIFICATION.md` + script/grep audit documentado.
- **40-02:** Fixes CSS (focus gaps, contraste si falla checklist).
- **40-03:** Fixes templates/JS + tests unitarios + E2E.

## Known issues (pre-audit)

| ID | Source | Issue |
|----|--------|-------|
| A11Y-EXP-01 | 38-REVIEW WR-04 | `.export-instructions summary` sin `:focus-visible` |
| A11Y-EXP-02 | 38-REVIEW WR-01 | Export submit: Enter sin `preventDefault` cuando disabled |
| A11Y-EXP-03 | 38-REVIEW WR-03 | Timeouts apilados en admin-export.js |
| A11Y-EXP-04 | 38-REVIEW IN-02 | `aria-describedby` en submit bloqueado cuando total==0 |
| A11Y-EXP-05 | base.html | Avatar img `alt=""` — verificar si necesita nombre o decorativo explícito |
| A11Y-EXP-06 | footer | Añadir `role="contentinfo"` si checklist landmarks lo exige |

## References

- `DESIGN.md`, `PRODUCT.md` — WCAG 2.2 AA, focus, motion
- `.planning/phases/33-auth-templates/33-UI-SPEC.md` — Accessibility Contract
- `.planning/phases/38-admin-export/38-REVIEW.md` — WR-01–04, IN-02
- `tests/unit/views/test_*_template.py` — patrones de assert HTML
- `tests/e2e/` — smoke, login, contact, publish
