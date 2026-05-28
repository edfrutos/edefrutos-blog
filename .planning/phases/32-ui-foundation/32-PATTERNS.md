# Phase 32: UI Foundation — Pattern Map

**Mapped:** 2026-05-21

## Files to Create/Modify

| File | Role | Closest Analog |
|------|------|----------------|
| `static/css/app.css` | Extend design tokens + admin/auth components | Existing `:root`, `.card`, `.empty-state` (lines 1–789) |
| `templates/macros/ui.html` | Jinja macros page_header, empty_state | `templates/macros/images.html` |
| `templates/auth/login.html` | Pilot migration style= → classes | Self (current inline styles) |
| `tests/unit/views/test_login_template.py` | Regression: no inline styles on login | `tests/integration/test_auth_csrf.py` (login GET) |

## CSS Patterns (app.css)

**Token block** — append after existing `:root` vars (~line 47):

```css
--space-xs: 4px;
--space-sm: 8px;
--radius-lg: 12px;
```

**Component section** — new block before `@media (max-width: 768px)`:

```css
/* Admin & Auth */
.auth-panel { max-width: 420px; margin: var(--space-2xl) auto; ... }
```

**Card modifiers** — extend existing `.card` block (~334):

```css
.card--compact { padding: var(--space-md); }
.card--flush { padding: 0; overflow: hidden; }
```

## Macro Pattern (images.html)

```jinja
{% macro responsive_image(...) %}
...
{% endmacro %}
```

**ui.html** follows same: top-level macros, no extends, imported via `{% from 'macros/ui.html' import page_header %}`.

## Admin Header Pattern (dashboard.html — reference only, not modified fase 32)

```html
<div class="flex items-center justify-between" style="margin-bottom: 24px;">
  <div>
    <h1 style="font-size: 1.6em; ...">Panel de administración</h1>
    <p class="text-muted" style="font-size: 0.9em;">...</p>
  </div>
  <div class="flex gap-2">...</div>
</div>
```

→ Target: `{% call page_header('Panel', subtitle) %}...{% endcall %}` in fase 35.

## Login Inline Styles to Replace

| Line | Current | Target class |
|------|---------|--------------|
| 5 | wrapper inline | `.auth-panel` |
| 7 | h1 inline | `.auth-panel__title` |
| 8 | p inline | `.auth-panel__lead` |
| 34–41 | flex row inline | `.auth-panel__row`, `.auth-panel__remember`, `.auth-panel__link` |
| 44 | button inline | `.auth-panel__submit .btn.btn-primary` |
| 49–51 | footer inline | `.auth-panel__link` |

## Verification Pattern

Integration tests use `csrf_client.get('/auth/login')` — see `tests/integration/test_auth_csrf.py`.

Add assertion: `b'style=' not in response.data` for login page after migration.

---

*Phase: 32-ui-foundation*
