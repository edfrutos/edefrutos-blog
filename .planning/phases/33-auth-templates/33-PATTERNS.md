# Phase 33: Auth Templates — Pattern Map

**Mapped:** 2026-05-21

## Reference Implementation

**Gold standard:** `templates/auth/login.html` (fase 32+33 a11y)

```html
<div class="auth-panel">
  <div class="card">
    <h1 class="auth-panel__title">...</h1>
    <p class="auth-panel__lead">...</p>
    <form>...</form>
    <p class="text-center text-muted mt-2">
      <a class="auth-panel__link">...</a>
    </p>
  </div>
</div>
```

## Password Toggle JS Pattern (target)

```javascript
function togglePwd(inputId, btnId) {
  const input = document.getElementById(inputId);
  const btn   = document.getElementById(btnId);
  const hidden = input.type === 'password';
  input.type = hidden ? 'text' : 'password';
  btn.textContent = hidden ? 'Ocultar' : 'Mostrar';
  btn.setAttribute('aria-pressed', hidden ? 'true' : 'false');
}
```

## Routes for Tests

| Template | GET path |
|----------|----------|
| login | `/auth/login` |
| register | `/auth/register` |
| forgot | `/auth/forgot-password` |
| pending | `/auth/pending` |
| reset | `/auth/reset-password/{token}` — requires valid token via `User.generate_reset_token()` |

## Files to Modify

| File | Changes |
|------|---------|
| `static/css/app.css` | +`.auth-panel__grid`, `__hint`, `__status-body` |
| `templates/auth/register.html` | full migration |
| `templates/auth/forgot_password.html` | full migration |
| `templates/auth/reset_password.html` | full migration + JS fix |
| `templates/auth/pending.html` | full migration |
| `templates/auth/login.html` | autocomplete attrs only |
| `tests/unit/views/test_auth_templates.py` | new — all auth pages no style= |

---

*Phase: 33-auth-templates*
