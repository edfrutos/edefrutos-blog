---
phase: 32-ui-foundation
plan: 02
subsystem: ui
tags: [jinja, macros, auth, login, pytest]

requires:
  - phase: 32-ui-foundation plan 01
    provides: "CSS classes .auth-panel* and .admin-page-header*"
provides:
  - "templates/macros/ui.html (page_header, empty_state)"
  - "login.html sin inline styles (piloto UI-01)"
  - "tests/unit/views/test_login_template.py"
affects: [phase-33-auth, phase-35-admin-dashboard]

tech-stack:
  added: []
  patterns:
    - "Jinja macros import via {% from 'macros/ui.html' import ... %}"
    - "Template regression: assert no style= in rendered HTML"

key-files:
  created:
    - templates/macros/ui.html
    - tests/unit/views/test_login_template.py
  modified:
    - templates/auth/login.html

key-decisions:
  - "login.html usa clases auth-panel, no macro page_header"
  - "Tests usan app.test_client() (patrón unit/views)"

patterns-established:
  - "page_header macro con {% call %} para slot acciones"
  - "empty_state macro con heading/body params obligatorios"

requirements-completed: [UI-01]

duration: 15min
completed: 2026-05-21
---

# Phase 32 Plan 02 Summary

**Macros Jinja reutilizables y login migrado a clases CSS — cero `style=` inline.**

## Accomplishments

- `templates/macros/ui.html` con `page_header` y `empty_state`
- `login.html` refactorizado a `.auth-panel*`; copy intacto ("Entrar", etc.)
- 2 tests nuevos; 114 unit tests en verde (+2)

## Files Created/Modified

- `templates/macros/ui.html` — macros admin UI
- `templates/auth/login.html` — piloto sin inline styles
- `tests/unit/views/test_login_template.py` — regresión UI-01

## Verification

- `grep 'style=' templates/auth/login.html` → sin matches ✓
- `pytest tests/unit/views/test_login_template.py tests/integration/test_auth_csrf.py` — 7 passed ✓
- `pytest tests/unit/` — 114 passed ✓
