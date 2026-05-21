# Phase 16 Research — Open redirect login

**Researched:** 2026-05-21
**Scope:** SEC-01 / SEC-01b

## Vulnerability

`views/auth.py:64-66` — `redirect(next_page or url_for('main.blog'))` sin validar `next_page`.

Vector: `GET /auth/login?next=https://attacker.example` → POST login → 302 a dominio externo.

## Fix pattern (Flask/Werkzeug)

Validación estándar para destinos post-login:

1. Strip whitespace
2. Must start with single `/`, not `//`
3. Reject backslashes in path
4. `werkzeug.urls.url_parse(target)` — reject if `scheme` or `netloc` set

No whitelist needed for this app — all internal routes are path-relative.

## Form persistence gap

Form POST to `/auth/login` without query string loses `next` from GET. Hidden field with **pre-validated** value fixes legitimate `/admin` redirects.

## Test layout

| Layer | File | Covers |
|-------|------|--------|
| Unit | `tests/unit/utils/test_url_safe.py` | Helper edge cases |
| Integration | `tests/integration/test_auth_redirect.py` | SEC-01b HTTP flow with CSRF |

Reuse `csrf_client`, `extract_csrf_token`, `ADMIN_USERNAME`/`ADMIN_PASSWORD` from existing conftest.

## Pyright

Add `utils/url_safe.py` to `strict[]` — same pattern as `url_safe` sibling utils.

## Out of scope

- `@login_required` redirect handling (Flask-Login default)
- Rate limit on login
- Prueba browser Playwright (integración HTTP suficiente per CONTEXT D-13)
