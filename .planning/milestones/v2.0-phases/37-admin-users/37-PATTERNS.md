# Phase 37: Admin Users - Pattern Map

**Mapped:** 2026-05-28
**Files analyzed:** 5 (new/modified)
**Analogs found:** 5 / 5

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `static/css/app.css` | config | transform | `static/css/app.css` (Post Form / EasyMDE append, phase 36) | exact |
| `templates/admin/users.html` | component | request-response | `templates/admin/dashboard.html` | exact |
| `templates/admin/user_edit.html` | component | request-response | `templates/auth/profile.html` | role-match |
| `templates/macros/ui.html` | component | transform | `templates/macros/ui.html` (current macro) | exact |
| `tests/unit/views/test_admin_users_template.py` | test | request-response | `tests/unit/views/test_admin_dashboard_template.py` | exact |

**Read-only (no changes):** `views/admin.py` — `users()`, `user_edit()` supply `users`, `filter_status`, `pending_count`, `user`.

## Pattern Assignments

### `static/css/app.css` (config, transform)

**Analog:** Phase 36 CSS append pattern + existing Admin Dashboard / Profile blocks in `static/css/app.css`

**Insertion point** (after EasyMDE block ends ~line 1448, before `@media (max-width: 768px)` nav block):

```1455:1458:static/css/app.css
@media (max-width: 768px) {
    nav {
        flex-wrap: wrap;
        padding: 8px 16px;
```

Append new section `/* Admin Users */` **after** the EasyMDE rules (line ~1448) and **before** the global `@media (max-width: 768px)` block. Precedent from phase 36: Post Form inserted before EasyMDE; phase 37 goes after EasyMDE per UI-SPEC.

**Section comment pattern** (from phase 35):

```1029:1031:static/css/app.css
/* Admin Dashboard */

.admin-stats {
```

**Reuse — do not reimplement** (extend only where UI-SPEC adds helpers):

| Class | Lines | Phase 37 usage |
|-------|-------|----------------|
| `.card--flush` | 370 | users table wrapper |
| `.badge-success/warning/info` | 498–500 | status badges |
| `.auth-panel__grid` | 830–840 | name/password grids in user_edit |
| `.profile-layout`, `.profile-section-title*` | 861–887 | user_edit grid + section headings |
| `.admin-table*`, `.admin-page-header*` | 1120–1194 | users list table + header |
| `.profile-actions` | 919–926 | optional reference for `.admin-user-form-actions` (same flex pattern) |

**New classes to append** (full inventory from `37-UI-SPEC.md` Component Inventory):
- `.admin-users-filters`, `.admin-users-filters__count`, `.admin-users-section`
- `.admin-page-header__subtitle--alert`
- `.badge-deactivated` (add near badge block ~498 or in Admin Users section)
- `.admin-table__email`, `.admin-table__subname`, `.admin-table__role-muted`
- `.admin-user-sidebar`, `.admin-user-avatar`, `.admin-user-meta`, `.admin-user-self-warning`, `.admin-user-form-actions`
- `.form-check-list`, `.form-check`, `.form-check__hint`, `.form-check--disabled`

**Token usage pattern** (match existing admin sections):

```1124:1127:static/css/app.css
.admin-table__date {
    font-size: 0.875em;
    color: var(--text-muted);
}
```

Copy this muted-meta pattern for new `.admin-table__email`, `__subname`, `__role-muted`.

---

### `templates/admin/users.html` (component, request-response)

**Analog:** `templates/admin/dashboard.html`

**Imports pattern** (lines 1–2):

```1:2:templates/admin/dashboard.html
{% extends "base.html" %}
{% from 'macros/ui.html' import page_header, empty_state %}
```

**page_header + subtitle + actions** (lines 8–11, 59–61):

```8:11:templates/admin/dashboard.html
{% set drafts = posts|length - published %}
{% set subtitle = published ~ ' publicado' ~ ('s' if published != 1 else '') ~ ' · ' ~ drafts ~ ' borrador' ~ ('es' if drafts != 1 else '') %}

{% macro post_row(post) %}
```

```59:61:templates/admin/dashboard.html
{% call page_header('Panel de administración', subtitle) %}
<a href="{{ url_for('admin.post_new') }}" class="btn btn-primary btn-sm">Nuevo post</a>
{% endcall %}
```

For users.html: set `subtitle` when `pending_count > 0`; pass `subtitle_class='admin-page-header__subtitle--alert'` (after macro extension); action = `Volver al panel` → `admin.dashboard`.

**Admin table wrapper** (lines 100–103):

```100:103:templates/admin/dashboard.html
<div class="admin-posts-section">
    <div class="card card--flush">
        <div class="admin-table-wrap">
            <table class="admin-table">
```

For users.html: use `.admin-users-section` instead of `.admin-posts-section`; same `.card.card--flush` > `.admin-table-wrap` > `.admin-table`.

**Semantic table headers** (lines 105–111):

```105:111:templates/admin/dashboard.html
                <thead>
                    <tr>
                        <th scope="col">Título</th>
                        <th scope="col">Estado</th>
                        <th scope="col">Vistas</th>
                        <th scope="col">Fecha</th>
                        <th scope="col">Acciones</th>
```

**Row actions + inline forms + confirm** (lines 35–54):

```35:54:templates/admin/dashboard.html
        <div class="admin-table__actions">
            {% if post.is_published %}
            <a href="{{ url_for('main.post_detail', slug=post.slug) }}"
               class="btn btn-outline btn-sm" target="_blank">Ver</a>
            {% endif %}
            <a href="{{ url_for('admin.post_edit', post_id=post.id) }}"
               class="btn btn-primary btn-sm">Editar</a>
            <form method="POST" action="{{ url_for('admin.post_toggle', post_id=post.id) }}" class="admin-table__inline-form">
                <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                <button type="submit" class="btn btn-warning btn-sm">
                    {{ 'Despublicar' if post.is_published else 'Publicar' }}
                </button>
            </form>
            <form method="POST" action="{{ url_for('admin.post_delete', post_id=post.id) }}"
                  class="admin-table__inline-form"
                  onsubmit="return confirm('¿Eliminar «{{ post.title }}»? Esta acción no se puede deshacer.')">
                <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                <button type="submit" class="btn btn-danger btn-sm">Eliminar</button>
            </form>
        </div>
```

Map to users.html actions — preserve existing routes and confirm strings from current template:

```94:113:templates/admin/users.html
            {% if user.is_approved and user.is_active %}
            <form method="POST" action="{{ url_for('admin.user_reject', user_id=user.id) }}" style="display:inline;"
                  onsubmit="return confirm('¿Desactivar a {{ user.username }}?')">
              ...
            </form>
            {% endif %}
            ...
            <form method="POST" action="{{ url_for('admin.user_delete', user_id=user.id) }}" style="display:inline;"
                  onsubmit="return confirm('¿Eliminar permanentemente a {{ user.username }}? Esta acción no se puede deshacer.')">
```

Replace `style="display:inline;"` with `class="admin-table__inline-form"`; wrap actions in `.admin-table__actions`; remove emojis from button text.

**Badges pattern** (lines 24–28):

```24:28:templates/admin/dashboard.html
        {% if post.is_published %}
        <span class="badge badge-success">Publicado</span>
        {% else %}
        <span class="badge badge-warning">Borrador</span>
        {% endif %}
```

For users: `badge-warning` (Pendiente), `badge-success` (Activo), `badge-deactivated` (Desactivado), `badge-info` (Admin), `.admin-table__role-muted` for non-admin "Usuario".

**Empty state** (lines 148–151):

```148:151:templates/admin/dashboard.html
{% else %}
<div class="card">
    {{ empty_state('Sin posts todavía', 'Crea el primer artículo del blog.') }}
    <p class="text-center mt-2">
```

For users: `empty_state('No hay usuarios con este filtro', 'Prueba otro filtro o espera nuevas solicitudes de registro.', show_icon=False)`.

**Filter tabs** (new — no exact analog in dashboard; partial match `base.html` nav `aria-current`):

```22:22:templates/base.html
               {% if request.endpoint in ['main.blog', 'main.index', 'main.post_detail'] %}class="active" aria-current="page"{% endif %}>Inicio</a>
```

Filter loop preserves current users.html logic (lines 20–28) but wraps in `.admin-users-filters`, adds `aria-current="page"` on active tab, uses `.admin-users-filters__count` for pending badge.

**Self-row guard** (preserve from current template, lines 85–115):

```85:85:templates/admin/users.html
            {% if user.id != current_user.id %}
```

---

### `templates/admin/user_edit.html` (component, request-response)

**Analog:** `templates/auth/profile.html`

**Imports + page_header** (lines 1–10):

```1:10:templates/auth/profile.html
{% extends "base.html" %}
{% from 'macros/ui.html' import page_header %}

{% block title %}Mi perfil — EdeFrutos Blog{% endblock %}

{% block content %}

{% call page_header('Mi perfil') %}
<a href="{{ url_for('main.blog') }}" class="btn btn-outline btn-sm">Volver</a>
{% endcall %}
```

For user_edit: `page_header('Editar usuario', '@' ~ user.username)` + action `Volver a usuarios` → `admin.users`.

**Two-column layout** (lines 12–13, 65–66):

```12:13:templates/auth/profile.html
<div class="profile-layout">

    <div class="profile-sidebar card text-center">
```

```65:66:templates/auth/profile.html
    <div class="profile-form card">
        <form method="POST" enctype="multipart/form-data" id="profileForm">
```

For user_edit: `.profile-layout` > `.admin-user-sidebar.card` + `.admin-user-form.card` (sidebar uses new admin-user-* classes; layout grid reuses `.profile-layout`).

**Section titles** (lines 69, 99–102):

```69:69:templates/auth/profile.html
            <h2 class="profile-section-title">Datos personales</h2>
```

```99:102:templates/auth/profile.html
            <h2 class="profile-section-title profile-section-title--spaced">
                Cambiar contraseña
                <span class="auth-panel__hint">(opcional)</span>
            </h2>
```

Map to: «Datos de la cuenta», «Estado y permisos», «Cambiar contraseña» with `profile-section-title--spaced` on sections 2–3.

**Name grid** (lines 71–84):

```71:84:templates/auth/profile.html
            <div class="auth-panel__grid">
                <div class="form-group">
                    <label for="first_name">Nombre</label>
                    <input type="text" id="first_name" name="first_name"
                           value="{{ current_user.first_name or '' }}"
                           placeholder="Tu nombre" autocomplete="given-name">
                </div>
                <div class="form-group">
                    <label for="last_name">Apellidos</label>
                    ...
                </div>
            </div>
```

Replace inline `style="display: grid..."` blocks in user_edit with `.auth-panel__grid` (name row + password row).

**Form actions footer** (lines 128–131):

```128:131:templates/auth/profile.html
            <div class="profile-actions">
                <a href="{{ url_for('main.blog') }}" class="btn btn-outline">Cancelar</a>
                <button type="submit" class="btn btn-primary">Guardar cambios</button>
            </div>
```

Use `.admin-user-form-actions` (UI-SPEC) — same flex justify-between pattern as `.profile-actions`.

**Self-edit admin checkbox — preserve exactly** (from current user_edit, lines 118–134):

```118:134:templates/admin/user_edit.html
                <label style="display: flex; align-items: center; gap: 10px; cursor: pointer; font-weight: 400;
                              {{ 'opacity: 0.5; pointer-events: none;' if user.id == current_user.id }}">
                    <input type="checkbox" name="is_admin" style="width: auto; accent-color: var(--primary);"
                           {{ 'checked' if user.is_admin }}
                           {{ 'disabled' if user.id == current_user.id }}>
                    ...
                </label>
                {% if user.id == current_user.id %}
                <!-- Campo oculto para mantener is_admin=on cuando el checkbox está disabled -->
                <input type="hidden" name="is_admin" value="on">
                {% endif %}
```

Refactor markup to `.form-check` / `.form-check--disabled` / `.form-check__hint` — **do not change** disabled + hidden field logic.

**Remove embedded style block** (lines 166–175 — delete entirely):

```166:175:templates/admin/user_edit.html
<style>
@media (max-width: 640px) {
    div[style*="grid-template-columns: 1fr 2fr"] {
        grid-template-columns: 1fr !important;
    }
    ...
</style>
```

Responsive behavior comes from existing `.profile-layout` (639px) and `.auth-panel__grid` (639px) in app.css.

**Sidebar meta** (partial analog from profile.html lines 50–61):

```50:61:templates/auth/profile.html
        <div class="profile-meta">
            <strong class="profile-meta__name">{{ current_user.full_name }}</strong>
            <p class="text-muted profile-meta__email">{{ current_user.email }}</p>
            <div class="profile-meta__details">
                {% if current_user.is_admin %}
                <span class="badge badge-info">Administrador</span>
                {% endif %}
                ...
            </div>
        </div>
```

Use `.admin-user-meta` for date/posts rows; avatar initial in `.admin-user-avatar`; self-warning in `.admin-user-self-warning`.

**Skip password toggles** — optional per RESEARCH; profile.html toggles (lines 107–123) add JS scope not required for phase 37.

---

### `templates/macros/ui.html` (component, transform)

**Analog:** Current `page_header` macro — backward-compatible extension

**Current signature** (lines 1–13):

```1:13:templates/macros/ui.html
{% macro page_header(title, subtitle=None) %}
<div class="admin-page-header">
  <div>
    <h1 class="admin-page-header__title">{{ title }}</h1>
    {% if subtitle %}
    <p class="admin-page-header__subtitle">{{ subtitle }}</p>
    {% endif %}
  </div>
  {% if caller %}
  <div class="admin-page-header__actions">{{ caller() }}</div>
  {% endif %}
</div>
{% endmacro %}
```

**Extension pattern** — add optional third param `subtitle_class=''`:

```jinja
{% macro page_header(title, subtitle=None, subtitle_class='') %}
...
<p class="admin-page-header__subtitle {{ subtitle_class }}">{{ subtitle }}</p>
```

Default empty string preserves all existing callers (dashboard, profile, post_form). users.html passes `subtitle_class='admin-page-header__subtitle--alert'` when `pending_count > 0`.

**empty_state** — use as-is (lines 15–23); users list calls with `show_icon=False`.

---

### `tests/unit/views/test_admin_users_template.py` (test, request-response)

**Analog:** `tests/unit/views/test_admin_dashboard_template.py` + `tests/unit/views/test_post_form_template.py`

**Module docstring + imports** (lines 1–7):

```1:7:tests/unit/views/test_admin_dashboard_template.py
"""UI-04: admin dashboard template uses CSS classes, no inline styles."""

from __future__ import annotations

from models import db
from models.post import Post
from models.user import User
```

Use `UI-06` docstring for admin users; import `User` for seeding + 403 test.

**Emoji + inline style guard** (lines 9–33):

```9:33:tests/unit/views/test_admin_dashboard_template.py
DECORATIVE_EMOJIS = ('⬇', '📝')

def _seed_post(app, admin_user) -> None:
    ...

def test_admin_dashboard_has_no_inline_styles(logged_in_client, app, admin_user) -> None:
    _seed_post(app, admin_user)
    response = logged_in_client.get('/admin/')
    assert response.status_code == 200
    html = response.data.decode()
    assert 'style=' not in html
    assert '<style>' not in html
    for emoji in DECORATIVE_EMOJIS:
        assert emoji not in html
```

Phase 37 emoji set: `('⚠️', '✏️', '👥', '📅', '🔑', '📝', '💾')`. Test both `/admin/users` and `/admin/users/{id}/edit`.

**Layout markers test** (lines 36–47):

```36:47:tests/unit/views/test_admin_dashboard_template.py
def test_admin_dashboard_uses_admin_layout(logged_in_client, app, admin_user) -> None:
    ...
    assert 'admin-table' in html
    assert 'Panel de administración' in html
    assert 'Exportar WordPress' in html
```

For users: assert `admin-users-filters`, `admin-table`, `Usuarios`, `Volver al panel`, `scope="col"`.

**403 non-admin pattern** (lines 50–71):

```50:71:tests/unit/views/test_admin_dashboard_template.py
def test_admin_dashboard_requires_admin(app) -> None:
    client = app.test_client()
    with app.app_context():
        user = User.create_user(
            username='regular',
            email='regular@example.com',
            password='SecurePass123!',
            is_admin=False,
            is_approved=True,
            is_active=True,
        )
        ...
    response = client.get('/admin/')
    assert response.status_code == 403
```

Duplicate for `GET /admin/users` and optionally `GET /admin/users/{id}/edit`.

**Edit layout test** (from post_form edit title pattern, lines 47–51):

```47:51:tests/unit/views/test_post_form_template.py
def test_post_form_edit_uses_edit_title(logged_in_client, app, admin_user) -> None:
    post_id = _seed_post(app, admin_user)
    response = logged_in_client.get(f'/admin/post/{post_id}/edit')
    assert response.status_code == 200
    assert 'Editar post' in response.data.decode()
```

For user_edit: seed or use admin_user id; assert `profile-layout`, `admin-user-sidebar`, `Editar usuario`, `Guardar cambios`.

**Fixtures** — reuse from `tests/unit/conftest.py`:

```52:61:tests/unit/conftest.py
@pytest.fixture(scope='function')
def logged_in_client(app, admin_user):
    """Cliente con sesión admin autenticada."""
    client = app.test_client()
    response = client.post(
        '/auth/login',
        data={'username': ADMIN_USERNAME, 'password': ADMIN_PASSWORD},
    )
    assert response.status_code == 302, f'Login falló: {response.status_code}'
    return client
```

**Optional filter test** — seed pending user, `GET /admin/users?filter=pending`, assert `Pendientes` tab + row content.

---

## Shared Patterns

### page_header macro + caller actions
**Source:** `templates/macros/ui.html`, used in `templates/admin/dashboard.html`
**Apply to:** `users.html`, `user_edit.html`

```59:61:templates/admin/dashboard.html
{% call page_header('Panel de administración', subtitle) %}
<a href="{{ url_for('admin.post_new') }}" class="btn btn-primary btn-sm">Nuevo post</a>
{% endcall %}
```

### Admin table structure
**Source:** `templates/admin/dashboard.html` + `static/css/app.css` `.admin-table*`
**Apply to:** `users.html`

```100:103:templates/admin/dashboard.html
    <div class="card card--flush">
        <div class="admin-table-wrap">
            <table class="admin-table">
```

### CSRF on all POST forms
**Source:** `templates/admin/dashboard.html`, `templates/admin/users.html`
**Apply to:** All inline row actions in users.html, main form in user_edit.html

```43:44:templates/admin/dashboard.html
                <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                <button type="submit" class="btn btn-warning btn-sm">
```

### Self-edit privilege preservation
**Source:** `templates/admin/user_edit.html` (lines 131–134)
**Apply to:** `user_edit.html` only — hidden `is_admin` when checkbox disabled

### confirm() on destructive actions
**Source:** `templates/admin/dashboard.html` (line 50), current `users.html` (lines 96, 110)
**Apply to:** Desactivar, Eliminar in users.html — copy strings verbatim from UI-SPEC

### Backend variable contract (read-only)
**Source:** `views/admin.py`

```191:194:views/admin.py
    return render_template('admin/users.html',
                           users=all_users,
                           filter_status=filter_status,
                           pending_count=pending_count)
```

```199:201:views/admin.py
def user_edit(user_id: int) -> ResponseReturnValue:
    """Edición completa de un usuario por parte del admin."""
    user = User.query.get_or_404(user_id)
```

### Regression test no-inline-styles contract
**Source:** `tests/unit/views/test_admin_dashboard_template.py`
**Apply to:** `test_admin_users_template.py` — assert no `style=`, no `<style>`, no decorative emojis

### Two-wave plan structure
**Source:** `.planning/phases/35-admin-dashboard/`, `.planning/phases/36-admin-post-form/36-PATTERNS.md`
**Apply to:** Plan 37-01 (CSS only) → Plan 37-02 (templates + macro + tests)

---

## No Analog Found

| File | Role | Data Flow | Reason |
|------|------|-----------|--------|
| — | — | — | All phase 37 files have direct analogs |

**Partial analog note:** Filter tabs with `aria-current` combine `users.html` existing loop + `base.html` nav `aria-current` pattern — no dedicated filter component exists yet.

---

## Metadata

**Analog search scope:** `templates/admin/`, `templates/auth/`, `templates/macros/`, `static/css/app.css`, `tests/unit/views/`, `views/admin.py`
**Files scanned:** 12
**Pattern extraction date:** 2026-05-28

**Backend routes for tests (read-only):**

| Route | GET path | Template vars |
|-------|----------|---------------|
| `admin.users` | `/admin/users?filter=` | `users`, `filter_status`, `pending_count` |
| `admin.user_edit` | `/admin/users/<id>/edit` | `user` |

**Pre-migration debt (preserve behavior, remove presentation debt):**

| File | `style=` | `<style>` | Emojis |
|------|----------|-----------|--------|
| `users.html` | ~18 | none | ⚠️✏️👥 |
| `user_edit.html` | ~32 | yes (166–175) | ⚠️✏️📅🔑📝💾 |

---

*Phase: 37-admin-users*
