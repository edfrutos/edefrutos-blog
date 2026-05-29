# Phase 38: Admin Export - Pattern Map

**Mapped:** 2026-05-29
**Files analyzed:** 4 (new/modified)
**Analogs found:** 4 / 4 (1 partial analog for JS — first page-specific script)

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `templates/admin/export.html` | component | request-response | `templates/admin/dashboard.html` | exact |
| `static/css/app.css` | config | transform | `static/css/app.css` (Admin Users append, phase 37) | exact |
| `static/js/admin-export.js` | utility | event-driven | `static/js/app.js` | role-match |
| `tests/unit/views/test_admin_export_template.py` | test | request-response | `tests/unit/views/test_admin_dashboard_template.py` | exact |

**Read-only (no changes):** `views/admin.py` — `export()`, `export_download()` supply `total`, `published`, `drafts`.

## Pattern Assignments

### `templates/admin/export.html` (component, request-response)

**Analog:** `templates/admin/dashboard.html` (header + stats) + current `templates/admin/export.html` (form contract, preserve GET params)

**Imports pattern** (from dashboard):

```1:2:templates/admin/dashboard.html
{% extends "base.html" %}
{% from 'macros/ui.html' import page_header, empty_state %}
```

For export.html: import `page_header` only — **do not** use `empty_state` (D-19 uses `.admin-export-warning` instead).

**page_header + Volver al panel** (dashboard lines 59–61; users.html phase 37 pattern):

```59:61:templates/admin/dashboard.html
{% call page_header('Panel de administración', subtitle) %}
<a href="{{ url_for('admin.post_new') }}" class="btn btn-primary btn-sm">Nuevo post</a>
{% endcall %}
```

Target export markup:

```jinja
{% set subtitle = 'Genera un fichero .xml en formato WXR 1.2 listo para importar en WordPress → Herramientas → Importar → WordPress.' %}

{% call page_header('Exportar a WordPress', subtitle) %}
<a href="{{ url_for('admin.dashboard') }}" class="btn btn-outline btn-sm">Volver al panel</a>
{% endcall %}
```

**Remove legacy header** (lines 6–14 of current export.html): flex + inline h1 + «← Posts».

**Admin stats row — 3 cards with modifier** (dashboard lines 63–75):

```63:75:templates/admin/dashboard.html
<div class="admin-stats">
    <dl class="admin-stat-card" aria-label="Total posts">
        <dt class="admin-stat-card__label">Total posts</dt>
        <dd class="admin-stat-card__value">{{ posts|length }}</dd>
    </dl>
    <dl class="admin-stat-card" aria-label="Publicados">
        <dt class="admin-stat-card__label">Publicados</dt>
        <dd class="admin-stat-card__value">{{ published }}</dd>
    </dl>
    <dl class="admin-stat-card" aria-label="Borradores">
        <dt class="admin-stat-card__label">Borradores</dt>
        <dd class="admin-stat-card__value">{{ drafts }}</dd>
    </dl>
```

Export uses `admin-stats admin-stats--3` and backend vars `total`, `published`, `drafts` (not `posts|length`). Values use neutral `--dark` via `.admin-stat-card__value` — **remove** legacy per-card semantic colors (lines 20–28).

**Form card + section title** (profile.html / user_edit.html):

```34:37:templates/admin/export.html
<div class="card">
  <h2 style="font-size:1.15em;color:var(--dark);margin-bottom:20px;">Opciones de exportación</h2>

  <form method="GET" action="{{ url_for('admin.export_download') }}" id="exportForm">
```

Replace h2 inline styles with:

```jinja
<h2 class="profile-section-title">Opciones de exportación</h2>
```

**GET form contract — preserve exactly** (current export.html lines 37–37, 47–74):

```37:37:templates/admin/export.html
  <form method="GET" action="{{ url_for('admin.export_download') }}" id="exportForm">
```

Radio `name="filter"` values must remain: `published` (default checked), `all`, `drafts`. Field names: `site_url`, `site_title`. **No CSRF** — GET download, not POST.

**Radio cards — refactor from legacy inline labels** (lines 44–81):

Current pattern to replace:

```44:55:templates/admin/export.html
        <label style="display:flex;align-items:center;gap:10px;font-weight:400;cursor:pointer;
                      padding:12px 16px;border:1px solid var(--border);border-radius:8px;
                      transition:border-color .2s;" id="opt-published">
          <input type="radio" name="filter" value="published" checked
                 onchange="updatePreview()" style="width:auto;accent-color:var(--primary);">
          <div>
            <strong>Solo publicados</strong>
            <span class="text-muted" style="font-size:0.85em;display:block;">
              {{ published }} post{{ 's' if published != 1 else '' }} · Recomendado para migración de contenido activo
            </span>
          </div>
        </label>
```

Target structure (fieldset a11y + new classes; partial analog from user_edit `form-check`):

```jinja
<fieldset class="form-group">
    <legend>¿Qué posts exportar?</legend>
    <div class="export-options">
        <label class="export-option">
            <input type="radio" name="filter" value="published" checked>
            <div>
                <strong>Solo publicados</strong>
                <span class="export-option__hint">{{ published }} post(s) · Recomendado...</span>
            </div>
        </label>
        {# all, drafts — same pattern #}
    </div>
</fieldset>
```

Remove: `id="opt-*"`, `onchange="updatePreview()"`, all `style=` on labels/inputs.

**Form fields** (profile.html form-group pattern, lines 86–90):

```86:90:templates/auth/profile.html
            <div class="form-group">
                <label for="email">Email *</label>
                <input type="email" id="email" name="email"
                       value="{{ current_user.email }}" required autocomplete="email">
            </div>
```

For `site_url`: add `class="form-control--mono"`, hint in `<p class="form-hint">` (not inline p styles). Preserve `value="https://"` default from legacy line 94.

**Empty guard + submit disabled** (current lines 140–151 — refactor, preserve logic):

```140:151:templates/admin/export.html
    {% if total == 0 %}
    <div style="background:#fef3c7;border:1px solid #f59e0b;border-radius:8px;
                padding:14px 18px;margin-bottom:20px;color:#92400e;font-size:0.9em;">
      ⚠️ No hay posts en el blog todavía. Crea al menos uno antes de exportar.
    </div>
    {% endif %}

    <div class="flex gap-2 items-center flex-wrap">
      <button type="submit" class="btn btn-primary"
              {% if total == 0 %}disabled style="opacity:.5;cursor:not-allowed;"{% endif %}>
        ⬇ Descargar XML para WordPress
      </button>
```

Target: `.admin-export-warning` with `role="status"`, `.export-form-actions`, native `disabled` only (no inline opacity), plain CTA text, `id="exportSubmit"`.

**Form actions partial analog** (user_edit.html lines 134–137):

```134:137:templates/admin/user_edit.html
            <div class="admin-user-form-actions">
                <a href="{{ url_for('admin.users') }}" class="btn btn-outline">Cancelar</a>
                <button type="submit" class="btn btn-primary">Guardar cambios</button>
            </div>
```

Export uses `.export-form-actions` (flex wrap, no border-top) — Cancelar → `admin.dashboard`.

**External script — first page-specific defer load** (D-15; no exact template analog — post_form uses CDN inline):

```jinja
<script src="{{ url_for('static', filename='js/admin-export.js') }}" defer></script>
```

Optional: add `v=config.ASSET_VERSION` like `base.html` line 113. **Remove** entire inline `<script>` block (lines 158–187).

**Delete list:** all 37× `style=`, emojis ⬇⚠️, inline handlers, legacy header link.

---

### `static/css/app.css` (config, transform)

**Analog:** Phase 37 Admin Users append + Admin Dashboard stats block

**Insertion point** — append `/* Admin Export */` **after** Admin Users section ends, **before** global `@media (max-width: 768px)`:

```1585:1591:static/css/app.css
.form-check--disabled {
    opacity: 0.5;
    pointer-events: none;
}

@media (max-width: 768px) {
    nav {
```

**Section comment pattern** (phase 35/37):

```1029:1031:static/css/app.css
/* Admin Dashboard */

.admin-stats {
```

```1455:1457:static/css/app.css
/* Admin Users */

.admin-users-filters {
```

**Reuse — do not reimplement:**

| Class | Lines | Phase 38 usage |
|-------|-------|----------------|
| `.admin-stats`, `.admin-stat-card*` | 1031–1079 | Stats row base; add `.admin-stats--3` modifier only |
| `.profile-section-title` | 874–887 | «Opciones de exportación» |
| `.form-group`, `label`, inputs | 417–425 | site_url, site_title |
| `.card` | (global) | Form wrapper |
| `.btn`, `.btn-primary`, `.btn-outline` | 350+ | Actions |
| `.btn:disabled` | 410–415 | Empty guard + loading state |
| `.text-muted` | (global) | Label parenthetical on site_url |

**Disabled button tokens** (D-13 — replace legacy inline opacity):

```410:415:static/css/app.css
.btn:disabled,
.btn[aria-disabled="true"] {
    opacity: 0.55;
    cursor: not-allowed;
    transform: none;
}
```

**Warning banner analog** — copy token pattern from `.admin-user-self-warning`:

```1531:1541:static/css/app.css
.admin-user-self-warning {
    margin-top: var(--space-md);
    padding: var(--space-sm) var(--space-md);
    background: var(--warning-bg);
    border: 1px solid var(--warning-border, #fcd34d);
    border-radius: var(--radius-md);
    font-size: 0.875em;
    color: var(--warning-text, #92400e);
    text-align: left;
    line-height: 1.4;
}
```

New `.admin-export-warning` — same tokens, page-level banner (margin-bottom, no margin-top dependency on sidebar).

**Radio card partial analog** — structure mirrors `.form-check` (flex, gap, accent-color):

```1561:1574:static/css/app.css
.form-check {
    display: flex;
    align-items: flex-start;
    gap: var(--space-sm);
    cursor: pointer;
    font-weight: 400;
}

.form-check input[type="checkbox"] {
    width: auto;
    margin-top: 0.2em;
    accent-color: var(--primary);
    flex-shrink: 0;
}
```

Export `.export-option` extends this for bordered cards + `.export-option--selected` + `:has(input:checked)` fallback — full rules in `38-UI-SPEC.md` Component Inventory.

**New classes to append** (wave 1):
- `.admin-stats--3`
- `.export-options`, `.export-option`, `.export-option__hint`, `.export-option--selected`, `.export-option:has(input:checked)`
- `.form-hint`, `.form-control--mono`
- `.export-preview`, `.export-preview__filename`, `.export-preview__meta`
- `.export-instructions`, `.export-instructions__note`
- `.admin-export-warning`
- `.export-form-actions`

**Do not insert** before EasyMDE or inside Admin Dashboard block.

---

### `static/js/admin-export.js` (utility, event-driven)

**Analog:** `static/js/app.js` (IIFE + `'use strict'` + guarded init)

**Module wrapper pattern** (app.js lines 1–3):

```1:3:static/js/app.js
(function() {
    'use strict';

```

**Guarded element binding** (app.js lines 153–155 — bind only if DOM nodes exist):

```153:155:static/js/app.js
    var profileBtn = document.getElementById('profileBtn');
    var profileDropdown = document.getElementById('profileDropdown');
    if (profileBtn && profileDropdown) {
```

Export equivalent: `if (!form || !submit) return;` inside `initExportForm()`.

**Legacy behavior to migrate — anti-pattern** (export.html lines 158–172 — **do not copy**):

```158:172:templates/admin/export.html
<script>
// Resaltar la opción seleccionada
document.querySelectorAll('input[name="filter"]').forEach(radio => {
  radio.addEventListener('change', () => {
    document.querySelectorAll('label[id^="opt-"]').forEach(l => {
      l.style.borderColor = 'var(--border)';
      l.style.background  = 'white';
    });
    const selected = document.querySelector('input[name="filter"]:checked');
    if (selected) {
      const lbl = selected.closest('label');
      lbl.style.borderColor = 'var(--primary)';
      lbl.style.background  = 'rgba(102,126,234,.05)';
    }
  });
});
```

**Replace with classList toggle** on `.export-option` / `.export-option--selected` (D-06).

**Filename preview — preserve logic** (export.html lines 178–186):

```178:186:templates/admin/export.html
function updatePreview() {
  // Solo actualiza el nombre visual; el timestamp real lo pone el servidor
  const now = new Date();
  const ts = now.toISOString().slice(0,10).replace(/-/g,'') + '-' +
             now.toTimeString().slice(0,5).replace(':','');
  document.getElementById('filename-preview').textContent =
    `wordpress-export-${ts}.xml`;
}
updatePreview();
```

Use `var` + `function` style to match app.js (not arrow functions).

**New submit loading behavior** (not in legacy — D-11/D-12):

```javascript
form.addEventListener('submit', function () {
    if (submit.disabled) return;
    submit.disabled = true;
    submit.textContent = LOADING_LABEL;  // 'Generando…'
    submit.setAttribute('aria-busy', 'true');
    window.setTimeout(function () {
        // Only re-enable if export was allowed (pitfall 2 — track data-empty or initial disabled)
        submit.disabled = false;
        submit.textContent = SUBMIT_LABEL;
        submit.removeAttribute('aria-busy');
    }, 30000);
});
```

**Init entry point** — use `DOMContentLoaded` (defer script; app.js binds at EOF without DOMContentLoaded because loaded in base.html body end):

```javascript
document.addEventListener('DOMContentLoaded', initExportForm);
```

**Do not merge into `app.js`** (D-14) — load only on export page.

---

### `tests/unit/views/test_admin_export_template.py` (test, request-response)

**Analog:** `tests/unit/views/test_admin_dashboard_template.py` + `tests/unit/views/test_admin_users_template.py`

**Module docstring + imports** (dashboard lines 1–7):

```1:7:tests/unit/views/test_admin_dashboard_template.py
"""UI-04: admin dashboard template uses CSS classes, no inline styles."""

from __future__ import annotations

from models import db
from models.post import Post
from models.user import User
```

Use `UI-07` docstring for admin export; reuse `_seed_post` from dashboard test.

**Emoji + inline style guard** (dashboard lines 9–33):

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

Phase 38 emoji set: `DECORATIVE_EMOJIS = ('⬇', '⚠️', '⚠')`. Route: `GET /admin/export`.

**Layout markers test** (dashboard lines 36–47):

```36:47:tests/unit/views/test_admin_dashboard_template.py
def test_admin_dashboard_uses_admin_layout(logged_in_client, app, admin_user) -> None:
    ...
    assert 'admin-stats' in html
    assert 'Panel de administración' in html
    assert 'Exportar WordPress' in html
```

Export asserts: `admin-stats`, `admin-stats--3`, `Exportar a WordPress`, `Volver al panel`, `export-options` or `export-option`, `Descargar XML para WordPress`, `#exportForm` or `id="exportForm"`.

**403 non-admin pattern** (dashboard lines 50–71):

```50:71:tests/unit/views/test_admin_dashboard_template.py
def test_admin_dashboard_requires_admin(app) -> None:
    client = app.test_client()
    with app.app_context():
        user = User.create_user(
            username='regular',
            ...
            is_admin=False,
            ...
        )
    ...
    response = client.get('/admin/')
    assert response.status_code == 403
```

Duplicate for `GET /admin/export`.

**Optional tests** (D-24 discretion):
- `test_admin_export_includes_external_script` — `admin-export.js` in HTML; no inline `updatePreview` in `<script>` body
- `test_admin_export_empty_guard` — 0 posts: `admin-export-warning`, submit `disabled`

**Fixtures** — reuse `logged_in_client`, `app`, `admin_user` from `tests/unit/conftest.py`.

---

## Shared Patterns

### page_header macro + caller actions
**Source:** `templates/macros/ui.html`, `templates/admin/dashboard.html`
**Apply to:** `export.html`

```1:13:templates/macros/ui.html
{% macro page_header(title, subtitle=None, subtitle_class='') %}
<div class="admin-page-header">
  <div>
    <h1 class="admin-page-header__title">{{ title }}</h1>
    {% if subtitle %}
    <p class="admin-page-header__subtitle {{ subtitle_class }}">{{ subtitle }}</p>
    {% endif %}
  </div>
  {% if caller %}
  <div class="admin-page-header__actions">{{ caller() }}</div>
  {% endif %}
</div>
{% endmacro %}
```

### Admin stats cards (dl + aria-label)
**Source:** `templates/admin/dashboard.html` + `static/css/app.css` `.admin-stats*`
**Apply to:** `export.html` with `.admin-stats--3` modifier

### GET form download (no CSRF)
**Source:** current `templates/admin/export.html` + `views/admin.py::export_download`
**Apply to:** `export.html` — preserve `method="GET"`, query params `filter`, `site_url`, `site_title`

```439:449:views/admin.py
@admin_bp.route('/export/download')
@admin_required
def export_download() -> ResponseReturnValue:
    """Genera y descarga el fichero WXR."""
    ...
    filter_type = request.args.get('filter', 'published')   # all | published | drafts
    site_url    = request.args.get('site_url', '').strip() or 'https://example.com'
    site_title  = request.args.get('site_title', '').strip() or 'Blog exportado'
```

### Backend template variables (read-only)
**Source:** `views/admin.py::export()`

```428:436:views/admin.py
def export() -> ResponseReturnValue:
    """Página de opciones de exportación."""
    total = Post.query.count()
    published = Post.query.filter_by(is_published=True).count()
    drafts = total - published
    return render_template('admin/export.html',
                           total=total,
                           published=published,
                           drafts=drafts)
```

### Warning tokens (not empty_state)
**Source:** `.admin-user-self-warning` in app.css
**Apply to:** `.admin-export-warning` when `total == 0`

### Disabled submit styling
**Source:** `.btn:disabled` in app.css
**Apply to:** empty guard + loading — native `disabled` attribute, no inline opacity

### Regression test no-inline-styles contract
**Source:** `tests/unit/views/test_admin_dashboard_template.py`
**Apply to:** `test_admin_export_template.py`

### Two-wave plan structure
**Source:** phases 35–37 (D-23)
**Apply to:** Plan 38-01 (CSS + JS stub) → Plan 38-02 (template + JS complete + tests)

### Vanilla JS IIFE convention
**Source:** `static/js/app.js`
**Apply to:** `admin-export.js` — `'use strict'`, guarded init, no global pollution except none needed

---

## No Analog Found

| File | Role | Data Flow | Reason |
|------|------|-----------|--------|
| — | — | — | All phase 38 files have direct or partial analogs |

**Partial analog notes:**

| Need | Closest existing | Gap |
|------|------------------|-----|
| Page-specific defer script in template | `base.html` app.js load | First admin page with own `static/js/*.js` — follow defer + optional `ASSET_VERSION` |
| Radio card group | `.form-check` / `.form-check-list` | Checkboxes, not bordered radio cards — use UI-SPEC `.export-option*` |
| Fieldset + legend for radios | None in admin templates | New a11y pattern per UI-SPEC; no duplicate `<label>` on form-group |
| Submit loading + 30s timeout | None | New client behavior (ROADMAP criterion 2) |

---

## Metadata

**Analog search scope:** `templates/admin/`, `templates/auth/`, `templates/macros/`, `static/css/app.css`, `static/js/`, `tests/unit/views/`, `views/admin.py`
**Files scanned:** 14
**Pattern extraction date:** 2026-05-29

**Backend routes for tests (read-only):**

| Route | GET path | Template vars |
|-------|----------|---------------|
| `admin.export` | `/admin/export` | `total`, `published`, `drafts` |
| `admin.export_download` | `/admin/export/download?filter=&site_url=&site_title=` | (attachment response — unchanged) |

**Pre-migration debt (preserve behavior, remove presentation debt):**

| File | `style=` | `<style>` | Inline `<script>` | Emojis |
|------|----------|-----------|-------------------|--------|
| `export.html` | 37 | none | yes (lines 158–187) | ⬇ ⚠️ (×2) |

**Verification commands (wave 2):**

```bash
! rg 'style=' templates/admin/export.html
! rg '<script>' templates/admin/export.html  # only external src line allowed
pytest tests/unit/views/test_admin_export_template.py -q
```

---

*Phase: 38-admin-export*
