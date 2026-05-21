# Phase 11: Flujos E2E críticos — Research

**Researched:** 2026-05-20
**Domain:** Playwright + Flask CSRF + EasyMDE + session cookies
**Confidence:** HIGH

## Summary

La fase 11 extiende `tests/e2e/conftest.py` (fase 10) para alinear la app bajo prueba con integración HTTP: CSRF on, rate limit reset, mock de `enqueue_message`. Tres módulos Playwright validan login (cookie de sesión), publicación (EasyMDE + redirect a `/blog`) y contacto (WTForms + flash).

**Recomendación:** Fixture `logged_in_page` function-scoped; `helpers.py` con `extract_csrf_token` copiado de integración; monkeypatch function-scoped con lista `mail_capture`; post content vía `.CodeMirror textarea`.

<user_constraints>
## From CONTEXT.md (locked)

- CSRF True en e2e_app session
- Login UI admin/admin123
- Post: E2E-{uuid}, publish, verify on /blog
- Contact: mock mail + flash success
- 3 files: test_login_admin, test_publish_post, test_contact_form
</user_constraints>

<phase_requirements>
| ID | Description | Research Support |
|----|-------------|------------------|
| TEST-12 | Login, publish post, contact CSRF | Fixtures + 3 browser modules |
</phase_requirements>

## Paridad con integración HTTP

| Flujo | Integración | E2E browser |
|-------|-------------|-------------|
| Login | `test_auth_csrf.py` POST + csrf_token | Fill form, expect redirect /blog |
| Contact | `test_contact.py` mock enqueue | Fill labels, flash + mail_capture |
| Post | `test_functional.py` HTTP CRUD | UI EasyMDE + link en blog |

## EasyMDE en Playwright

EasyMDE oculta `#content` y usa CodeMirror. Patrón:

```python
page.locator('.CodeMirror textarea').fill('# E2E body\n\nParagraph')
page.get_by_role('button', name='Publicar').click()
```

Esperar `.CodeMirror` visible tras `goto('/admin/post/new')` con `expect(...).to_be_visible(timeout=15000)` si CDN lento.

## Smoke regression

`test_smoke_home.py` no usa POST; CSRF on no afecta GET `/` → `/blog`.

## Comando verificación

```bash
.venv/bin/pytest -o addopts="-ra" -m e2e tests/e2e/ -q
```

Esperado: 4 passed (smoke + 3 nuevos).

---
*Research for Phase 11 — TEST-12*
