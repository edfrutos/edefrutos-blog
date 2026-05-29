# Phase 34: Profile — Pattern Map

**Mapped:** 2026-05-28

## Reference Templates

| Pattern | Source |
|---------|--------|
| Page header | `templates/macros/ui.html` → `page_header` |
| Name grid | `templates/auth/register.html` → `.auth-panel__grid` |
| Password toggles | `templates/auth/register.html` → `.password-field` + toggle JS |
| Admin header layout | `.planning/phases/32-ui-foundation/32-UI-SPEC.md` |

## Target Template

**File:** `templates/auth/profile.html` (~250 lines, heavy inline styles + embedded `<style>`)

## CSS Destination

Append section `/* Profile */` after `/* Admin & Auth */` in `static/css/app.css`.

## Route for Tests

| Template | GET path | Auth |
|----------|----------|------|
| profile | `/auth/profile` | `@login_required` — fixture `logged_in_client` |

## Test Pattern

Unit tests use `app` from `tests/unit/conftest.py` + local login fixture (function-scoped):

```python
client = app.test_client()
client.post('/auth/login', data={'username': ADMIN_USERNAME, 'password': ADMIN_PASSWORD})
response = client.get('/auth/profile')
```

Import `ADMIN_USERNAME`, `ADMIN_PASSWORD` from `tests.conftest`.

## Files to Modify

| File | Changes |
|------|---------|
| `static/css/app.css` | +Profile section (~15 classes) |
| `templates/auth/profile.html` | full migration |
| `tests/unit/views/test_profile_template.py` | new |
| `tests/unit/conftest.py` | optional `logged_in_client` fixture |

---

*Phase: 34-profile*
