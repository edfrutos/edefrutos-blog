# Phase 37: Admin Users - Research

**Researched:** 2026-05-28
**Domain:** Flask/Jinja2 template migration + CSS (admin user list & edit screens)
**Confidence:** HIGH

## Summary

Phase 37 is a **template-only UI migration** of `admin/users.html` (~131 lines, 18× `style=`, emojis ⚠️✏️👥) and `admin/user_edit.html` (~177 lines, 32× `style=`, embedded `<style>` block, emojis ⚠️✏️📅🔑📝💾) to match the design system established in phases 32–36. Backend routes in `views/admin.py` (`users()`, `user_edit()`) and all POST action handlers remain **read-only** — the phase consumes four template variables only: `users`, `filter_status`, `pending_count`, `user`.

The implementation follows the proven **two-wave pattern** from phases 35–36: wave 1 appends a `/* Admin Users */` CSS section to `static/css/app.css` (after `/* EasyMDE */`, line ~1363); wave 2 migrates both templates, optionally extends the `page_header` macro for alert subtitles, and adds `tests/unit/views/test_admin_users_template.py`. Nearly all structural patterns already exist — `page_header`, `empty_state`, `.admin-table*`, `.profile-layout`, `.profile-section-title`, `.auth-panel__grid`, `.card--flush`, semantic `.badge-*` classes. New CSS is limited to filter bar, deactivated badge, table cell helpers, admin-user sidebar/form, and `.form-check*` (not yet in codebase).

**Primary recommendation:** Wave 1 adds all CSS from `37-UI-SPEC.md` Component Inventory; wave 2 mirrors `dashboard.html` table patterns for `users.html` and `profile.html` sidebar/form patterns for `user_edit.html`, with regression tests copied from `test_admin_dashboard_template.py` / `test_post_form_template.py`.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

#### Users list (users.html)

- **D-01:** **`page_header('Usuarios', subtitle)`** — subtitle cuando `pending_count > 0`: texto tipo «N usuario(s) pendiente(s) de aprobación» (sin ⚠️ emoji)
- **D-02:** Acción header: **Volver al panel** → `admin.dashboard` (sin flecha ← decorativa; coherente fase 35)
- **D-03:** Filtros como **botones link** existentes (Todos · Pendientes · Activos · Desactivados) en contenedor **`.admin-users-filters`**
- **D-04:** Badge contador en tab Pendientes cuando `pending_count > 0` — clase CSS **`.admin-users-filters__count`**, no `style=` inline
- **D-05:** Tabla en **`.card.card--flush` > `.admin-table-wrap` > `.admin-table`**; `scope="col"` en `<th>`
- **D-06:** Forms inline fila usan **`.admin-table__inline-form`** y **`.admin-table__actions`** (reutilizar fase 35)
- **D-07:** Acciones fila solo texto: **Editar**, **Aprobar**, **Desactivar**, **Hacer admin** / **Quitar admin**, **Eliminar** — sin ✏️
- **D-08:** Preservar **`confirm()`** en Desactivar y Eliminar (patrón D-15 fase 35)
- **D-09:** Ocultar acciones destructivas/admin para `user.id == current_user.id` — lógica Jinja actual intacta

#### Badges and empty state

- **D-10:** **Desactivado** → **`.badge-danger`** o **`.badge-deactivated`** con tokens (eliminar `style="background:#fee2e2…"`)
- **D-11:** Badges estándar: **Pendiente** `badge-warning`, **Activo** `badge-success`, **Admin** `badge-info`, rol no-admin texto muted con clase helper (no inline font-size)
- **D-12:** Sin usuarios en filtro: macro **`empty_state('No hay usuarios con este filtro', body hint)`** — sin emoji 👥

#### User edit (user_edit.html)

- **D-13:** Reutilizar **`.profile-layout`** (grid 1fr/2fr, responsive 639px) para sidebar + formulario — patrón fase 34
- **D-14:** Sidebar: avatar inicial circular, badges estado, meta fechas/posts — clases **profile-*** / **admin-user-meta*** donde aplique; **sin emojis** 📅🔑📝
- **D-15:** **`page_header('Editar usuario', subtitle opcional @username)`** + acción **Volver a usuarios** (sin ✏️, sin ←)
- **D-16:** Secciones form: **`.profile-section-title`** para «Datos de la cuenta», «Estado y permisos», «Cambiar contraseña»
- **D-17:** Grid nombre/apellidos: **`.auth-panel__grid`** o equivalente profile grid — sin `style="display:grid…"`
- **D-18:** Checkboxes permisos: clases CSS compartidas (p.ej. **`.form-check`**) — eliminar inline flex/gap/opacity; mantener lógica disabled admin propio + hidden `is_admin`
- **D-19:** Aviso «Estás editando tu propia cuenta»: **`.admin-user-self-warning`** (CSS), texto sin ⚠️ emoji
- **D-20:** Botón submit: **Guardar cambios** sin 💾
- **D-21:** Eliminar bloque **`<style>`** embebido — responsive grids en **`app.css`** sección Admin Users

#### Scope and plans

- **D-22:** **2 planes** — wave 1 CSS, wave 2 ambos templates + tests (patrón fases 35–36)
- **D-23:** Tests: `test_admin_users_template.py` — GET `/admin/users`, filtros layout, GET `/admin/users/{id}/edit`, 403 non-admin; sin emojis/style=

#### Scope exclusions

- **D-24:** No cambios backend, rutas, CSRF, lógica approve/reject/toggle/delete
- **D-25:** `export.html` — fase 38

### Claude's Discretion

- Copy exacto subtitle pending y empty_state body
- Nombre final badge desactivado: `.badge-danger` vs nueva `.badge-deactivated`
- Password toggles Mostrar/Ocultar en user_edit (no requerido en discuss — opcional si encaja sin scope creep)
- Clases auxiliares `.admin-table__email`, `__date` para celdas muted
- Número y nombres de tests

### Deferred Ideas (OUT OF SCOPE)

None — discussion stayed within phase scope.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| UI-06 | Listado de usuarios y edición (`admin/users.html`, `admin/user_edit.html`) con tabla responsive, filtros/tabs y badges de estado accesibles | Wave 1 CSS (filters, badges, table helpers, form-check, profile-layout extensions); wave 2 template migration using existing `.admin-table*`, `page_header`, `empty_state`, `aria-current` on filters; regression tests per established pattern |
</phase_requirements>

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| User list rendering | Frontend Server (Jinja2 SSR) | CDN/Static (CSS) | `views/admin.py:users()` passes query results; template owns table/filters markup |
| Filter navigation | Frontend Server | Browser | Link buttons with `?filter=` query param — no JS router |
| Row actions (approve/delete/etc.) | API/Backend (unchanged) | Frontend Server (forms) | POST forms with CSRF rendered in template; handlers in `views/admin.py` not modified |
| User edit form | Frontend Server | API/Backend (unchanged) | GET renders form; POST handled by existing `user_edit()` |
| Responsive table scroll | CDN/Static (CSS) | — | `.admin-table-wrap { overflow-x: auto }` already in app.css |
| Destructive action confirmation | Browser | — | `confirm()` on form `onsubmit` — client-side only |
| Access control (403) | API/Backend | — | `@admin_required` decorator — tests verify, no template change |

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Flask | 2.3.3+ [VERIFIED: requirements.txt] | SSR template rendering | Project stack — no migration |
| Jinja2 | (bundled with Flask) | Templates + macros | All admin UI uses server-rendered templates |
| Custom CSS (`app.css`) | in-repo | Design tokens + component classes | Phases 32–36 established pattern; no Tailwind/Bootstrap |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| `templates/macros/ui.html` | in-repo | `page_header`, `empty_state` | Both screens — import explicitly per D-07 fase 32 |
| Flask-Login | 0.6.3+ | `current_user` in templates | Self-row action hiding (D-09) |
| pytest | (project tests) | Template regression | Wave 2 — `tests/unit/conftest.py` fixtures |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Extend `page_header` macro with `subtitle_class` | Custom header markup duplicating macro | Macro extension is 1-line change, reusable for future alert subtitles — **recommended** |
| `.badge-deactivated` (UI-SPEC) | Reuse generic `.badge-danger` | UI-SPEC chose `.badge-deactivated` with `--error-bg/text` — semantic, distinct from button danger |
| New admin-user-edit grid | `.profile-layout` (locked D-13) | Already responsive at 639px — no new grid needed |

**Installation:** None — no new packages.

## Architecture Patterns

### System Architecture Diagram

```
Browser GET /admin/users?filter=*
        │
        ▼
views/admin.py::users()  [@admin_required]
        │  query User + pending_count
        ▼
render_template('admin/users.html',
                users, filter_status, pending_count)
        │
        ▼
Jinja2: page_header → admin-users-filters → admin-table | empty_state
        │
        ▼
HTML + app.css (tokens, admin-table, badges)


Browser GET /admin/users/<id>/edit
        │
        ▼
views/admin.py::user_edit()  [@admin_required]
        │  User.query.get_or_404
        ▼
render_template('admin/user_edit.html', user=user)
        │
        ▼
Jinja2: page_header → profile-layout
        ├── admin-user-sidebar (avatar, badges, meta)
        └── admin-user-form (sections, form-check, password grid)
        │
        ▼
HTML + app.css (profile-layout, form-check, admin-user-*)
```

### Recommended Project Structure

```
templates/admin/
├── users.html          # wave 2 — migrate
├── user_edit.html      # wave 2 — migrate
└── dashboard.html      # reference (table + page_header pattern)

templates/macros/
└── ui.html             # wave 2 — optional subtitle_class param

templates/auth/
└── profile.html        # reference (profile-layout, section titles)

static/css/
└── app.css             # wave 1 — append /* Admin Users */ after EasyMDE

tests/unit/views/
└── test_admin_users_template.py   # wave 2 — new
```

### Pattern 1: Admin Table Row Actions (from dashboard.html)

**What:** Inline POST forms inside `.admin-table__actions` with `.admin-table__inline-form`.
**When to use:** All row-level actions in `users.html` (Aprobar, Desactivar, Hacer admin, Eliminar).
**Example:**

```jinja
{# Source: templates/admin/dashboard.html [VERIFIED: codebase] #}
<div class="admin-table__actions">
    <a href="{{ url_for('admin.user_edit', user_id=user.id) }}"
       class="btn btn-outline btn-sm">Editar</a>
    <form method="POST" action="{{ url_for('admin.user_reject', user_id=user.id) }}"
          class="admin-table__inline-form"
          onsubmit="return confirm('¿Desactivar a {{ user.username }}?')">
        <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
        <button type="submit" class="btn btn-warning btn-sm">Desactivar</button>
    </form>
</div>
```

### Pattern 2: Profile Layout for Edit Screen (from profile.html)

**What:** Two-column grid `.profile-layout` with sidebar card + form card.
**When to use:** `user_edit.html` per D-13.
**Example:**

```jinja
{# Source: templates/auth/profile.html [VERIFIED: codebase] #}
<div class="profile-layout">
    <div class="admin-user-sidebar card">...</div>
    <div class="admin-user-form card">...</div>
</div>
```

### Pattern 3: Filter Tabs with aria-current

**What:** Link buttons styled `.btn-primary` (active) / `.btn-outline` (inactive) with `aria-current="page"`.
**When to use:** `.admin-users-filters` container per D-03, a11y contract in UI-SPEC.

```jinja
{# Source: 37-UI-SPEC.md + base.html nav pattern [VERIFIED: codebase] #}
<a href="{{ url_for('admin.users', filter=value) }}"
   class="btn btn-sm {{ 'btn-primary' if filter_status == value else 'btn-outline' }}"
   {% if filter_status == value %}aria-current="page"{% endif %}>
    {{ label }}
</a>
```

### Pattern 4: Self-Edit Admin Checkbox (preserve exactly)

**What:** Disabled checkbox + hidden field when editing own account.
**When to use:** `user_edit.html` — do not refactor logic (D-18, D-24).

```jinja
{# Source: templates/admin/user_edit.html [VERIFIED: codebase] #}
<label class="form-check{% if user.id == current_user.id %} form-check--disabled{% endif %}">
    <input type="checkbox" name="is_admin"
           {{ 'checked' if user.is_admin }}
           {{ 'disabled' if user.id == current_user.id }}>
    ...
</label>
{% if user.id == current_user.id %}
<input type="hidden" name="is_admin" value="on">
{% endif %}
```

### Anti-Patterns to Avoid

- **Inline styles:** Current templates have 18 + 32 occurrences — zero tolerance in migrated output (enforced by tests).
- **Embedded `<style>` blocks:** `user_edit.html` lines 166–175 hack responsive via attribute selectors — replace with existing `.profile-layout` / `.auth-panel__grid` media queries.
- **Emoji in UI copy:** Banned since phase 33; tests should assert absence of ⚠️✏️👥📅🔑📝💾.
- **Backend "cleanup":** Temptation to refactor `user_edit()` validation — explicitly out of scope (D-24).
- **Password show/hide toggles:** Optional discretion — adds JS scope; skip unless trivial reuse exists (none found in codebase).

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Page title + actions row | Custom flex header markup | `page_header` macro | Consistent with dashboard, post form, profile |
| Empty filter results | Custom card + emoji | `empty_state(..., show_icon=False)` | Accessible heading + body; no decorative emoji |
| Responsive data table | Custom table CSS | `.admin-table-wrap` + `.admin-table` | Horizontal scroll + semantic headers already defined |
| Two-column edit layout | New grid classes | `.profile-layout` | 639px breakpoint already tested in phase 34 |
| Name/password 2-col grids | Inline `display:grid` | `.auth-panel__grid` | Same 639px collapse as auth forms |
| Deactivated user badge colors | Inline hex `#fee2e2` | `.badge-deactivated` with CSS vars | Token consistency; meets D-10/D-11 |
| Permission checkboxes layout | Inline flex styles | `.form-check-list` + `.form-check` | Reusable for future admin forms |

**Key insight:** Phase 37 is assembly of existing primitives — the risk is reinventing layout/CSS that phases 32–36 already ship.

## Common Pitfalls

### Pitfall 1: Breaking Self-Edit is_admin Hidden Field

**What goes wrong:** Removing or relocating the hidden `<input name="is_admin" value="on">` causes admin to lose admin role on self-save.
**Why it happens:** Disabled checkbox doesn't submit; backend reads `is_admin == 'on'`.
**How to avoid:** Preserve exact conditional block from current template (Pattern 4).
**Warning signs:** POST self-edit test would fail (if added); manual save strips admin badge.

### Pitfall 2: Altering confirm() Messages or Routes

**What goes wrong:** Changing confirm text breaks copy contract; changing form actions breaks CSRF/action handlers.
**Why it happens:** Template refactor touches form attributes.
**How to avoid:** Copy confirm strings verbatim from UI-SPEC; keep `url_for()` targets unchanged.
**Warning signs:** Integration tests for approve/delete fail (out of scope but user-facing regression).

### Pitfall 3: page_header Subtitle Alert Without Macro Change

**What goes wrong:** Implementing red pending subtitle requires inline `style="color:var(--error)"` if macro lacks class param.
**Why it happens:** Current macro hardcodes `.admin-page-header__subtitle` only.
**How to avoid:** Extend macro with optional `subtitle_class=''` OR add BEM modifier hook; apply `.admin-page-header__subtitle--alert` per UI-SPEC.
**Warning signs:** `style=` assertion fails in tests.

### Pitfall 4: Table Not Using admin-table Class

**What goes wrong:** Plain `<table>` without `.admin-table` loses padding, font-size, header weight.
**Why it happens:** Current `users.html` uses bare `<table>` inside `.card`.
**How to avoid:** Wrap with `.card.card--flush` > `.admin-table-wrap` > `table.admin-table` per dashboard pattern.
**Warning signs:** Visual inconsistency; test layout assertion missing `admin-table`.

### Pitfall 5: Sidebar Badge Copy Drift

**What goes wrong:** Current edit sidebar uses "Inactivo" / "Administrador" / "Aprobado"; list uses "Desactivado" / "Admin" / "Activo".
**Why it happens:** UI-SPEC copywriting table specifies list badges; sidebar uses profile-adjacent labels.
**How to avoid:** Follow 37-UI-SPEC Copywriting Contract — align sidebar to **Administrador**, **Desactivado** (not Inactivo), meta labels without emoji prefixes.
**Warning signs:** Copy inconsistency across admin screens.

### Pitfall 6: CSS Insertion Point Wrong

**What goes wrong:** Admin Users CSS inserted before EasyMDE breaks section ordering convention.
**Why it happens:** app.css has ordered sections: Profile → Admin Dashboard → Post Form → EasyMDE.
**How to avoid:** Append `/* Admin Users */` **after** `/* EasyMDE */` block (~line 1363) per UI-SPEC.
**Warning signs:** Merge conflicts with phase 36 CSS; planner wave 1 task misplaced.

## Code Examples

### users.html Header + Filters (target structure)

```jinja
{# Source: 37-UI-SPEC.md + templates/admin/dashboard.html [VERIFIED: UI-SPEC + codebase] #}
{% extends "base.html" %}
{% from 'macros/ui.html' import page_header, empty_state %}

{% set subtitle = none %}
{% if pending_count > 0 %}
  {% set subtitle = pending_count ~ ' usuario' ~ ('s' if pending_count != 1 else '') ~ ' pendiente' ~ ('s' if pending_count != 1 else '') ~ ' de aprobación' %}
{% endif %}

{% call page_header('Usuarios', subtitle, subtitle_class='admin-page-header__subtitle--alert' if pending_count > 0 else '') %}
<a href="{{ url_for('admin.dashboard') }}" class="btn btn-outline btn-sm">Volver al panel</a>
{% endcall %}

<div class="admin-users-filters">
  {% for label, value in [('Todos','all'),('Pendientes','pending'),('Activos','active'),('Desactivados','inactive')] %}
  ...
  {% endfor %}
</div>
```

### page_header Macro Extension (recommended)

```jinja
{# Source: templates/macros/ui.html — proposed extension [ASSUMED: planner discretion] #}
{% macro page_header(title, subtitle=None, subtitle_class='') %}
<div class="admin-page-header">
  <div>
    <h1 class="admin-page-header__title">{{ title }}</h1>
    {% if subtitle %}
    <p class="admin-page-header__subtitle {{ subtitle_class }}">{{ subtitle }}</p>
    {% endif %}
  </div>
  ...
</div>
{% endmacro %}
```

### Regression Test Skeleton

```python
# Source: tests/unit/views/test_admin_dashboard_template.py [VERIFIED: codebase]
DECORATIVE_EMOJIS = ('⚠️', '✏️', '👥', '📅', '🔑', '📝', '💾')

def test_admin_users_has_no_inline_styles(logged_in_client):
    response = logged_in_client.get('/admin/users')
    assert response.status_code == 200
    html = response.data.decode()
    assert 'style=' not in html
    assert '<style>' not in html
    for emoji in DECORATIVE_EMOJIS:
        assert emoji not in html

def test_admin_users_uses_admin_layout(logged_in_client):
    html = logged_in_client.get('/admin/users').data.decode()
    assert 'admin-users-filters' in html
    assert 'admin-table' in html
    assert 'Usuarios' in html
    assert 'Volver al panel' in html
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Inline flex/grid headers | `page_header` macro + `.admin-page-header*` | Phase 32/35 | users.html still on old pattern — migrate now |
| Bare `<table>` in `.card` | `.card--flush` + `.admin-table-wrap` + `.admin-table` | Phase 35 | users.html last admin list using bare table |
| Emoji empty states | `empty_state` macro, `show_icon=False` | Phase 35 | users.html still uses 👥 emoji block |
| Embedded `<style>` responsive hacks | CSS classes with media queries | Phase 34/36 | user_edit.html still has embedded block |
| Inline badge hex colors | Semantic `.badge-*` + CSS vars | Phase 32 | Deactivated badge still inline in both templates |

**Deprecated/outdated:**
- Header link "← Posts" → **Volver al panel** (D-02)
- `style="display:inline;"` on forms → `.admin-table__inline-form` (D-06)

## Technical Debt Inventory (Pre-Migration)

| File | `style=` count | `<style>` block | Emojis | Backend vars |
|------|----------------|-----------------|--------|--------------|
| `templates/admin/users.html` | 18 [VERIFIED: grep] | none | ⚠️✏️👥 | `users`, `filter_status`, `pending_count` |
| `templates/admin/user_edit.html` | 32 [VERIFIED: grep] | yes (lines 166–175) | ⚠️✏️📅🔑📝💾 | `user` |

## Existing CSS Assets (Reuse — No Reimplementation)

| Class | Location in app.css | Status |
|-------|---------------------|--------|
| `.admin-table`, `.admin-table-wrap`, `.admin-table__actions`, `.admin-table__inline-form`, `.admin-table__date` | ~1120–1194 | ✅ Exists |
| `.admin-page-header*` | ~1146–1174 | ✅ Exists |
| `.card--flush` | line 370 | ✅ Exists |
| `.badge-success/warning/info` | ~498–500 | ✅ Exists |
| `.profile-layout`, `.profile-section-title`, `.profile-section-title--spaced` | ~861–887 | ✅ Exists |
| `.auth-panel__grid` | ~830–840 | ✅ Exists |
| `.badge-deactivated`, `.admin-users-filters*`, `.form-check*`, `.admin-user-*`, `.admin-table__email/subname/role-muted`, `.admin-page-header__subtitle--alert` | — | ❌ Wave 1 — per 37-UI-SPEC |

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Extend `page_header` with optional `subtitle_class` is acceptable in wave 2 (minor macro change) | Code Examples | Would need duplicate header markup or miss alert styling |
| A2 | UI-SPEC `.badge-deactivated` preferred over `.badge-danger` | Don't Hand-Roll | Visual inconsistency if planner picks wrong variant |
| A3 | Password show/hide toggles should be skipped (scope creep) | Anti-Patterns | Minor UX gap — acceptable per discretion |
| A4 | Empty state body: «Prueba otro filtro o espera nuevas solicitudes de registro.» per UI-SPEC | Code Examples | Copy drift if planner uses different hint |

## Open Questions

1. **Should wave 2 modify `templates/macros/ui.html`?**
   - What we know: UI-SPEC recommends `subtitle_class` param for pending alert subtitle.
   - What's unclear: Whether macro change counts as "backend" — it's shared infrastructure from phase 32.
   - Recommendation: Include macro extension in wave 2 plan 02 (template wave); backward-compatible default `subtitle_class=''`.

2. **Sidebar badge labels: Aprobado vs Activo?**
   - What we know: List screen uses Activo/Pendiente/Desactivado; current edit sidebar uses Aprobado/Pendiente/Inactivo.
   - What's unclear: UI-SPEC copy table focuses on list badges; sidebar shows multiple state dimensions.
   - Recommendation: Use UI-SPEC meta copy (Registro/Último acceso/Posts); badges: Administrador, Activo/Pendiente/Desactivado aligned with list semantics.

3. **Test coverage for filter states?**
   - What we know: D-23 requires filter layout verification; seeding users with different `is_approved`/`is_active` needed.
   - What's unclear: Exact test count (discretion).
   - Recommendation: Minimum 4 tests — no-inline-styles, layout markers, user_edit layout, 403 non-admin; optional 5th for `?filter=pending` with seeded pending user.

## Environment Availability

Step 2.6: SKIPPED — no external dependencies. Phase uses existing pytest + SQLite in-memory test config [VERIFIED: tests/unit/conftest.py].

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python 3.11+ | Flask app | ✓ | project standard | — |
| pytest | Wave 2 tests | ✓ | project tests | — |
| Flask test client | Template tests | ✓ | bundled | — |

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no (UI-only) | — |
| V3 Session Management | no (unchanged) | Flask-Login |
| V4 Access Control | yes (verify only) | `@admin_required` — test 403 for non-admin |
| V5 Input Validation | no (backend unchanged) | Existing server-side validation in `user_edit()` |
| V6 Cryptography | no (UI-only) | — |

### Known Threat Patterns

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| CSRF on POST actions | Spoofing | Preserve `csrf_token()` hidden inputs — do not remove/rename |
| Privilege escalation via self-edit | Elevation | Preserve disabled admin checkbox + hidden field pattern |
| Accidental admin action | Denial of Service | Preserve `confirm()` on Desactivar/Eliminar |
| Non-admin access to user management | Info Disclosure | `@admin_required` returns 403 — regression test required |

## Wave Plan Recommendation (for gsd-planner)

### Plan 37-01 (Wave 1 — CSS only)

**File:** `static/css/app.css`
**Insert:** After `/* EasyMDE */` section (~line 1363)
**Classes:** Full Component Inventory from `37-UI-SPEC.md`:
- `.admin-users-filters`, `.admin-users-filters__count`, `.admin-users-section`
- `.admin-page-header__subtitle--alert`
- `.badge-deactivated`
- `.admin-table__email`, `.admin-table__subname`, `.admin-table__role-muted`
- `.admin-user-sidebar`, `.admin-user-avatar`, `.admin-user-meta`, `.admin-user-self-warning`, `.admin-user-form-actions`
- `.form-check-list`, `.form-check`, `.form-check__hint`, `.form-check--disabled`

**Verify:** `grep -c 'admin-users-filters' static/css/app.css` returns 1+

### Plan 37-02 (Wave 2 — Templates + Tests)

**Files:**
- `templates/admin/users.html` — full migration
- `templates/admin/user_edit.html` — full migration + remove embedded `<style>`
- `templates/macros/ui.html` — optional `subtitle_class` param
- `tests/unit/views/test_admin_users_template.py` — new

**Depends on:** 37-01-SUMMARY.md

**Reference files:** `dashboard.html`, `profile.html`, `test_admin_dashboard_template.py`, `test_post_form_template.py`

## Sources

### Primary (HIGH confidence)
- `templates/admin/users.html`, `templates/admin/user_edit.html` — current debt inventory
- `templates/admin/dashboard.html` — table + page_header reference pattern
- `templates/auth/profile.html` — profile-layout reference
- `templates/macros/ui.html` — macro signatures
- `static/css/app.css` — existing class inventory (grep verified)
- `views/admin.py` — route vars and `@admin_required` (grep verified)
- `tests/unit/views/test_admin_dashboard_template.py`, `test_post_form_template.py` — test patterns
- `.planning/phases/37-admin-users/37-CONTEXT.md`, `37-UI-SPEC.md` — locked decisions

### Secondary (MEDIUM confidence)
- `.planning/phases/35-admin-dashboard/35-01-PLAN.md`, `35-02-PLAN.md` — wave structure precedent
- `.planning/phases/36-admin-post-form/36-PATTERNS.md` — CSS-append pattern

### Tertiary (LOW confidence)
- None — all critical claims verified against codebase

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — no new libraries; patterns verified in repo
- Architecture: HIGH — template-only scope with clear variable contract
- Pitfalls: HIGH — debt quantified; self-edit and CSRF patterns documented from source

**Research date:** 2026-05-28
**Valid until:** 2026-06-28 (stable CSS/template patterns)
