# Phase 11: Flujos E2E críticos — Pattern Map

**Mapped:** 2026-05-20

| New / modified | Analog | Pattern |
|----------------|--------|---------|
| `tests/e2e/conftest.py` (CSRF) | `tests/integration/conftest.py` `csrf_app` | `WTF_CSRF_ENABLED = True` after factory |
| `tests/e2e/helpers.py` | `tests/integration/conftest.py` | `extract_csrf_token` regex |
| `tests/e2e/test_login_admin.py` | `tests/integration/test_auth_csrf.py` | CSRF login → 302 |
| `tests/e2e/test_contact_form.py` | `tests/integration/test_contact.py` | mock enqueue + payload |
| `tests/e2e/test_publish_post.py` | `tests/integration/test_functional.py` post CRUD | UI publish |
| `logged_in_page` fixture | `tests/conftest.py` `logged_in_client` | session via UI |

**Blog title assertion:** `templates/blog.html` — título en `<h2><a>…</a></h2>` → `get_by_role('link', name=title)`.
