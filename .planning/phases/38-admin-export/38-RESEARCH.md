# Phase 38: Admin Export - Research

**Researched:** 2026-05-29
**Domain:** Flask/Jinja2 template migration + CSS + page-specific JS (`admin-export.js`)
**Confidence:** HIGH

## Summary

Phase 38 is a **template-only UI migration** of `templates/admin/export.html` (189 lines, **37× `style=`**, emojis ⬇⚠️, ~30 lines inline `<script>`) to match the design system from phases 32–37. Backend routes `views/admin.py::export()` and `export_download()` remain **read-only** — the phase consumes three template variables only: `total`, `published`, `drafts` [VERIFIED: `views/admin.py` lines 428–436].

Unlike phases 35–37 (CSS + templates only), this phase introduces the **first page-specific JavaScript file** in the project: `static/js/admin-export.js`. Currently only `static/js/app.js` is loaded globally from `base.html` [VERIFIED: codebase grep]. Export behaviors to migrate: radio card highlight (today via inline `style` manipulation), filename preview, and **new** submit loading state with 30s timeout reset (not present in legacy template — required by D-11/D-12).

The implementation follows the proven **two-wave pattern**: wave 1 appends `/* Admin Export */` CSS to `static/css/app.css` (after `/* Admin Users */`, ~line 1645) plus JS stub; wave 2 migrates `export.html`, completes `admin-export.js`, and adds `tests/unit/views/test_admin_export_template.py`. Nearly all structural patterns exist — `page_header`, `.admin-stats`/`.admin-stat-card*`, `.profile-section-title`, `.form-group`, `.btn:disabled`. New CSS is limited to `.admin-stats--3`, `.export-*`, `.form-hint`, `.form-control--mono`, `.admin-export-warning`, `.export-form-actions`.

**Primary recommendation:** Wave 1 ships full CSS from `38-UI-SPEC.md` Component Inventory + IIFE stub in `admin-export.js`; wave 2 replaces legacy header/stats/form markup per UI-SPEC template structure, externalizes all JS (class-based radio highlight, preview, submit loading), and adds regression tests mirroring `test_admin_dashboard_template.py` / `test_admin_users_template.py`.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

#### Header and stats

- **D-01:** **`page_header('Exportar a WordPress', subtitle)`** — subtitle describe formato WXR 1.2 (copy actual del párrafo intro, sin cambiar significado)
- **D-02:** Acción header: **Volver al panel** → `admin.dashboard` (sin flecha ← decorativa; coherente fases 35–37)
- **D-03:** Fila de stats reutiliza **`.admin-stats`** + **`.admin-stat-card`** del dashboard (fase 35): **Total posts**, **Publicados**, **Borradores** — 3 cards, mismos tokens; valores desde `total`, `published`, `drafts`

#### Export options (radio cards)

- **D-04:** Opciones de filtro (publicados / todos / borradores) como **cards radio** en contenedor **`.export-options`**
- **D-05:** Cada opción: **`.export-option`** con input radio + título + hint (counts dinámicos Jinja actuales)
- **D-06:** Resaltado selección: JS añade/quita **`.export-option--selected`** (borde primary + fondo sutil) — **no** manipular `style` inline desde JS
- **D-07:** Alternativa CSS-only con `:has(input:checked)` permitida como fallback si JS falla, pero la clase JS es el contrato principal (D-06)

#### Form fields and preview

- **D-08:** Sección formulario: **`.profile-section-title`** o equivalente admin para «Opciones de exportación»
- **D-09:** Campos `site_url` y `site_title` sin `style=` inline; hint URL en **`.form-hint`** o clase existente
- **D-10:** Bloque preview fichero: **`.export-preview`** (reemplaza div con background/border inline) — muestra `#filename-preview` + texto formato WXR

#### Loading and progress (ROADMAP criterion 2)

- **D-11:** Al submit del form GET: botón submit **disabled**, texto **Generando…**, **`aria-busy="true"`** en botón (o form)
- **D-12:** Reset automático del botón tras **30 segundos** si la descarga no completa (timeout fallback)
- **D-13:** Estado disabled del botón cuando `total == 0` vía clase CSS **`.btn--disabled`** o `disabled` nativo — **no** `style="opacity:.5"` inline

#### JavaScript (ROADMAP criterion 4)

- **D-14:** Mover todo JS de export a **`static/js/admin-export.js`**: highlight radio, preview filename, loading state + timeout reset
- **D-15:** Cargar script al final de `export.html` con `<script src="{{ url_for('static', filename='js/admin-export.js') }}" defer></script>`
- **D-16:** Cero bloque `<script>` inline en template (excepto nada — todo externo)

#### Instructions and empty state

- **D-17:** Instrucciones importación WordPress: mantener **`<details>` / `<summary>`** nativo «¿Cómo importar en WordPress?» — estilizado vía CSS **`.export-instructions`**, sin emoji ⚠️ en avisos
- **D-18:** Aviso markdown/imágenes dentro de details: texto plano, sin ⚠️ — usar **`.export-instructions__note`** si hace falta énfasis
- **D-19:** Cuando `total == 0`: banner **`.admin-export-warning`** (tokens warning) + botón submit disabled — **no** macro `empty_state` (contexto específico de export, formulario visible pero inactivo)

#### Actions and copy

- **D-20:** Botón submit: **Descargar XML para WordPress** — sin emoji ⬇
- **D-21:** Botón secundario: **Cancelar** → `admin.dashboard`
- **D-22:** Eliminar copy «← Posts» del header legacy

#### Scope and plans

- **D-23:** Patrón **2 planes** — wave 1 CSS (+ JS file stub si necesario), wave 2 template + JS completo + tests (patrón fases 35–37)
- **D-24:** Tests: `test_admin_export_template.py` — GET `/admin/export`, sin style=/emojis, admin-stats presente, 403 non-admin; opcional assert script src

#### Scope exclusions

- **D-25:** No cambios backend, rutas, lógica WXR, `generate_wxr`, filtros query
- **D-26:** No async/streaming export ni barra de progreso real (descarga GET síncrona)

### Claude's Discretion

- Copy exacto subtitle y hints (mantener significado actual)
- Nombres auxiliares: `.export-preview__filename`, `.export-option__hint`
- Si `:has()` puede sustituir parte del JS de highlight, reducir JS manteniendo D-06/D-11
- Número y nombres de tests; patrón `test_admin_dashboard_template.py`
- Orden secciones dentro del card formulario

### Deferred Ideas (OUT OF SCOPE)

None — discussion stayed within phase scope.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| UI-07 | Pantalla de exportación WordPress sin inline styles; progreso y acciones con componentes compartidos | Wave 1 CSS (`.export-*`, `.admin-stats--3`, `.form-hint`, `.admin-export-warning`); wave 2 template migration using `page_header`, `.admin-stats`, external `admin-export.js` with loading/timeout; regression tests per established pattern |
</phase_requirements>

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Export page rendering | Frontend Server (Jinja2 SSR) | CDN/Static (CSS) | `export()` passes counts; template owns layout/form markup |
| Stat cards (total/published/drafts) | Frontend Server | CDN/Static (CSS) | Server-computed counts rendered in `.admin-stat-card` |
| Filter selection UI | Browser (JS) | CDN/Static (CSS) | Radio highlight + preview are client-side; form values submitted via GET |
| WXR file generation | API/Backend (unchanged) | — | `export_download()` + `utils/wxr.generate_wxr` — not modified |
| Download delivery | API/Backend (unchanged) | Browser | `Response` with `Content-Disposition: attachment` triggers browser download |
| Submit loading feedback | Browser (JS) | — | Disable button, `aria-busy`, 30s reset — no server progress endpoint (D-26) |
| Empty guard (total==0) | Frontend Server (Jinja) | CDN/Static (CSS) | Jinja `{% if total == 0 %}` + native `disabled` on submit |
| Access control (403) | API/Backend | — | `@admin_required` — tests verify, no template change |

## Current export.html Inventory

### Inline styles — 37 attributes [VERIFIED: `rg 'style=' templates/admin/export.html`]

CONTEXT estimated ~25; actual count is **37** `style=` occurrences across **~29 elements**. Grouped by section:

| Section | Lines | Count | Legacy concern | Replacement |
|---------|-------|-------|----------------|-------------|
| Legacy header | 6–9 | 3 | Custom flex + h1 sizing | `page_header` macro |
| Stats grid | 18–29 | 10 | Grid + card padding + per-value semantic colors | `.admin-stats.admin-stats--3` + `.admin-stat-card*` (neutral `--dark` values) |
| Section h2 | 35 | 1 | Inline font-size/color | `.profile-section-title` |
| Radio container | 42 | 1 | Flex column gap | `.export-options` |
| Radio labels (×3) | 44–81 | 9 | Flex/border/padding on `<label>` + input accent + hint spans | `.export-option`, `.export-option__hint` |
| site_url field | 90, 95–96 | 3 | Muted span weight, monospace input, hint paragraph | `.text-muted`, `.form-control--mono`, `.form-hint` |
| Filename preview | 109–116 | 4 | Background/border block + code color + margins | `.export-preview`, `.export-preview__filename`, `.export-preview__meta` |
| Import details | 122–133 | 4 | Border/padding on details, summary, ol, note p | `.export-instructions`, `.export-instructions__note` |
| Empty warning | 141–142 | 1 | Hardcoded amber hex colors + emoji | `.admin-export-warning` + warning tokens |
| Submit button | 149 | 1 | `opacity:.5;cursor:not-allowed` when disabled | Native `disabled` + existing `.btn:disabled` |

### Emojis — 3 occurrences, 2 types [VERIFIED: export.html]

| Emoji | Location | Replacement |
|-------|----------|---------------|
| ⬇ | Submit button (line 150) | Remove — plain text «Descargar XML para WordPress» (D-20) |
| ⚠️ | Details note (line 134) | Remove — `.export-instructions__note` text only (D-18) |
| ⚠️ | Empty warning (line 143) | Remove — `.admin-export-warning` text only (D-19) |

### Inline JS behaviors to migrate [VERIFIED: export.html lines 158–187]

| Behavior | Current implementation | Target in `admin-export.js` | Notes |
|----------|------------------------|----------------------------|-------|
| Radio highlight on change | Sets `lbl.style.borderColor` / `background` inline | Toggle `.export-option--selected` class (D-06) | Must NOT set inline styles |
| Initial highlight | `dispatchEvent(new Event('change'))` on checked radio | `initSelectedOption()` on DOMContentLoaded | Sets class on load |
| Filename preview | `updatePreview()` — builds `wordpress-export-{YYYYMMDD-HHMM}.xml` | Same logic, external function | Server uses `%Y%m%d-%H%M%S` (includes seconds) [VERIFIED: admin.py:467] — preview is approximation, existing behavior |
| Radio onchange handlers | `onchange="updatePreview()"` inline (×3) | `addEventListener('change', ...)` | Remove inline handlers |
| Form submit loading | **Not implemented** | Disable `#exportSubmit`, text «Generando…», `aria-busy="true"`, 30s reset (D-11/D-12) | **New behavior** required by ROADMAP criterion 2 |

### Legacy markup to remove

- Header link «← Posts» (line 14) → «Volver al panel» via `page_header` (D-02, D-22)
- IDs `opt-published`, `opt-all`, `opt-drafts` on labels — not required by backend; optional keep for tests or drop in favor of `.export-option` class selectors
- Entire inline `<script>` block (lines 158–187)

## Existing CSS Classes to Reuse vs New

### Reuse (already in `app.css`) [VERIFIED: codebase]

| Class / macro | Location | Export usage |
|---------------|----------|--------------|
| `page_header` | `templates/macros/ui.html` | Title + WXR subtitle + «Volver al panel» (D-01/D-02) |
| `.admin-page-header__*` | app.css ~960+ | Via macro |
| `.admin-stats`, `.admin-stat-card`, `__label`, `__value` | app.css:1031–1079 | Stats row — add modifier `.admin-stats--3` for 3-col grid (dashboard default is 4-col) |
| `.profile-section-title` | app.css:874 | «Opciones de exportación» (D-08) |
| `.form-group`, `label`, inputs | app.css:417+ | site_url, site_title fields |
| `.card` | app.css | Form wrapper |
| `.btn`, `.btn-primary`, `.btn-outline`, `.btn-sm` | app.css | Actions |
| `.btn:disabled`, `.btn[aria-disabled="true"]` | app.css:410–415 | Empty guard + loading (D-13) — opacity 0.55, cursor not-allowed |
| `.text-muted` | app.css | Label parenthetical «(se incrusta en el XML)» |
| `.flex`, `.gap-2`, etc. | app.css utilities | Replace action row with `.export-form-actions` per UI-SPEC |

### Pattern reference (not direct reuse)

| Class | Reference | Export equivalent |
|-------|-----------|-------------------|
| `.admin-user-self-warning` | app.css:1531 | `.admin-export-warning` — same warning tokens, page-level banner (D-19) |

### New classes required (from `38-UI-SPEC.md`) [VERIFIED: UI-SPEC + grep confirms none exist yet]

| Class | Purpose |
|-------|---------|
| `.admin-stats--3` | 3-column grid modifier (vs dashboard 4-col) |
| `.export-options` | Radio card stack container |
| `.export-option` | Individual radio card label |
| `.export-option__hint` | Muted count/description under option title |
| `.export-option--selected` | JS-toggled selected state (D-06) |
| `.export-option:has(input:checked)` | CSS-only fallback (D-07) |
| `.form-hint` | URL field helper text (D-09) — **not yet in codebase** |
| `.form-control--mono` | Monospace on `#site_url` (D-09) |
| `.export-preview`, `__filename`, `__meta` | Filename preview block (D-10) |
| `.export-instructions`, `__note` | Styled `<details>` block (D-17/D-18) |
| `.admin-export-warning` | Empty guard banner (D-19) |
| `.export-form-actions` | Submit + Cancel row |

**CSS insertion point:** Append `/* Admin Export */` **after** `/* Admin Users */` block (ends ~line 1645) [VERIFIED: app.css]. Do not insert before EasyMDE or Admin Dashboard sections.

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Flask | 2.3.3+ [VERIFIED: requirements.txt] | SSR template rendering | Project stack — no migration |
| Jinja2 | (bundled) | Templates + macros | All admin UI server-rendered |
| Custom CSS (`app.css`) | in-repo | Design tokens + component classes | Phases 32–37 pattern |
| Vanilla JS (`admin-export.js`) | new file | Page-specific interactions | First page script; matches `app.js` IIFE style |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| `templates/macros/ui.html` | in-repo | `page_header` | Export header — import explicitly |
| Flask-Login | 0.6.3+ | Session auth | `@admin_required` on routes — tests only |
| pytest | (project tests) | Template regression | Wave 2 — `tests/unit/conftest.py` fixtures |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| JS class toggle (D-06) | CSS-only `:has(input:checked)` | `:has()` covers highlight but not submit loading — JS still required for D-11; keep both |
| `.btn--disabled` class | Native `disabled` attribute | UI-SPEC prefers native `disabled` + `.btn:disabled` — simpler, already styled |
| Merge into `app.js` | Separate `admin-export.js` | Locked D-14/D-15 — page-specific script loaded only on export page |
| `empty_state` macro | `.admin-export-warning` | Locked D-19 — form must remain visible when empty |

**Installation:** None — no new packages.

## Architecture Patterns

### System Architecture Diagram

```
Browser GET /admin/export
        │
        ▼
views/admin.py::export()  [@admin_required]
        │  Post.query counts → total, published, drafts
        ▼
render_template('admin/export.html', total, published, drafts)
        │
        ▼
Jinja2: page_header → admin-stats--3 → card/form → defer admin-export.js
        │
        ▼
HTML + app.css (tokens, export-*, admin-stats)


User submits form GET /admin/export/download?filter=&site_url=&site_title=
        │
        ▼
admin-export.js: disable submit, «Generando…», aria-busy, start 30s timer
        │
        ▼
views/admin.py::export_download()  [@admin_required, unchanged]
        │  filter posts → generate_wxr() → Response attachment
        ▼
Browser download dialog (page may or may not navigate away)
        │
        ▼
admin-export.js: 30s timeout resets button if still on page
```

### Recommended Project Structure

```
templates/admin/export.html     # migrated markup (wave 2)
static/css/app.css              # /* Admin Export */ section (wave 1)
static/js/admin-export.js       # new — radio, preview, loading (wave 1 stub, wave 2 full)
tests/unit/views/test_admin_export_template.py  # wave 2
```

### Pattern 1: page_header + admin-stats (from dashboard)

**What:** Reuse dashboard stat card markup with 3-column modifier.
**When to use:** D-01/D-03 locked.
**Example:**

```jinja
{# Source: templates/admin/dashboard.html + 38-UI-SPEC.md [VERIFIED: codebase] #}
{% from 'macros/ui.html' import page_header %}

{% set subtitle = 'Genera un fichero .xml en formato WXR 1.2 listo para importar en WordPress → Herramientas → Importar → WordPress.' %}

{% call page_header('Exportar a WordPress', subtitle) %}
<a href="{{ url_for('admin.dashboard') }}" class="btn btn-outline btn-sm">Volver al panel</a>
{% endcall %}

<div class="admin-stats admin-stats--3">
    <dl class="admin-stat-card" aria-label="Total posts">
        <dt class="admin-stat-card__label">Total posts</dt>
        <dd class="admin-stat-card__value">{{ total }}</dd>
    </dl>
    {# ... published, drafts ... #}
</div>
```

### Pattern 2: Fieldset for radio group (a11y)

**What:** Wrap `.export-options` in `<fieldset>` with `<legend>` for «¿Qué posts exportar?».
**When to use:** UI-SPEC Accessibility Contract — satisfies radio group labeling without ARIA workaround.
**Example:**

```jinja
{# Source: 38-UI-SPEC.md Accessibility Contract [VERIFIED: UI-SPEC] #}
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
        {# ... #}
    </div>
</fieldset>
```

**Note:** `<legend>` replaces standalone `<label>` on `.form-group` — remove duplicate label to avoid double announcement.

### Pattern 3: admin-export.js IIFE (match app.js style)

**What:** Self-contained IIFE, `'use strict'`, bind on DOMContentLoaded (via `defer`).
**When to use:** D-14/D-16 locked.

```javascript
// Source: static/js/app.js pattern + 38-UI-SPEC.md JS contract [VERIFIED: codebase + UI-SPEC]
(function () {
    'use strict';

    var SUBMIT_LABEL = 'Descargar XML para WordPress';
    var LOADING_LABEL = 'Generando…';
    var TIMEOUT_MS = 30000;

    function updatePreview() {
        var el = document.getElementById('filename-preview');
        if (!el) return;
        var now = new Date();
        var ts = now.toISOString().slice(0, 10).replace(/-/g, '') + '-' +
            now.toTimeString().slice(0, 5).replace(':', '');
        el.textContent = 'wordpress-export-' + ts + '.xml';
    }

    function setSelectedOption() {
        document.querySelectorAll('.export-option').forEach(function (label) {
            label.classList.remove('export-option--selected');
        });
        var checked = document.querySelector('input[name="filter"]:checked');
        if (checked) {
            var label = checked.closest('.export-option');
            if (label) label.classList.add('export-option--selected');
        }
    }

    function initExportForm() {
        var form = document.getElementById('exportForm');
        var submit = document.getElementById('exportSubmit');
        if (!form || !submit) return;

        document.querySelectorAll('input[name="filter"]').forEach(function (radio) {
            radio.addEventListener('change', function () {
                setSelectedOption();
                updatePreview();
            });
        });

        setSelectedOption();
        updatePreview();

        form.addEventListener('submit', function () {
            if (submit.disabled) return;
            submit.disabled = true;
            submit.textContent = LOADING_LABEL;
            submit.setAttribute('aria-busy', 'true');
            window.setTimeout(function () {
                submit.disabled = false;
                submit.textContent = SUBMIT_LABEL;
                submit.removeAttribute('aria-busy');
            }, TIMEOUT_MS);
        });
    }

    document.addEventListener('DOMContentLoaded', initExportForm);
})();
```

### Anti-Patterns to Avoid

- **Inline style from JS:** Legacy sets `borderColor`/`background` on labels — violates D-06; use class toggle only.
- **POST form for download:** Backend expects GET with query params — do not change method (D-25).
- **Progress bar / fetch download:** D-26 excludes real progress — button loading state only.
- **empty_state when total==0:** D-19 requires warning banner + visible form.
- **Semantic colors on stat values:** Legacy used `--primary`/`--success`/`--warning` on counts — UI-SPEC uses neutral `--dark`.

## admin-export.js Behavior Contract

| Behavior | Selector / target | Contract | Source |
|----------|---------------------|----------|--------|
| Init | `DOMContentLoaded` | Bind listeners only if `#exportForm` exists | D-14 |
| Radio highlight | `.export-option` + `.export-option--selected` | On `change`: remove class from all, add to checked option's label | D-06 |
| CSS fallback | `.export-option:has(input:checked)` | Works without JS for visual state | D-07 |
| Filename preview | `#filename-preview` | Client approx `wordpress-export-{YYYYMMDD-HHMM}.xml` | Legacy + UI-SPEC |
| Submit loading | `#exportSubmit` | `disabled`, text «Generando…», `aria-busy="true"` | D-11 |
| Timeout reset | 30000ms | Restore label, re-enable, remove `aria-busy` | D-12 |
| Skip loading if already disabled | `#exportSubmit[disabled]` | When `total == 0`, submit handler should no-op | D-13/D-19 |

**Script load:** `<script src="{{ url_for('static', filename='js/admin-export.js') }}" defer></script>` at end of `{% block content %}` (D-15).

**Discretion — ASSET_VERSION:** `base.html` loads `app.js` with `v=config.ASSET_VERSION` for cache bust [VERIFIED: base.html:113]. UI-SPEC omits `v=` on export script — planner may add `v=config.ASSET_VERSION` for consistency (optional, low risk).

## Backend Template Variables (Read-Only)

[VERIFIED: `views/admin.py::export()` lines 428–436]

| Variable | Computation | Template usage | Changes needed |
|----------|-------------|----------------|----------------|
| `total` | `Post.query.count()` | Stat card, radio «Todos» hint, `{% if total == 0 %}`, submit disabled | **None** |
| `published` | `Post.query.filter_by(is_published=True).count()` | Stat card, radio «Solo publicados» hint | **None** |
| `drafts` | `total - published` | Stat card, radio «Solo borradores» hint | **None** |

**Form GET params (unchanged):** `filter` (`published`|`all`|`drafts`), `site_url`, `site_title` → `admin.export_download` [VERIFIED: admin.py:439–449].

**Download filename (server):** `wordpress-export-{YYYYMMDD-HHMMSS}.xml` UTC [VERIFIED: admin.py:467–468].

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Page header row | Custom flex + inline h1 styles | `page_header` macro | Consistent fases 35–37 |
| Stats grid | Inline CSS grid + colored values | `.admin-stats.admin-stats--3` + `.admin-stat-card*` | Token consistency; dashboard pattern |
| Radio card styling | JS inline style manipulation | `.export-option--selected` + CSS | D-06; testable; `:has()` fallback |
| Disabled button styling | `style="opacity:.5"` | Native `disabled` + `.btn:disabled` | Already in app.css:410 |
| Empty export message | `empty_state` macro | `.admin-export-warning` | D-19 — form stays visible |
| Warning banner colors | Hardcoded `#fef3c7` / `#f59e0b` | `--warning-bg/border/text` tokens | Matches `.admin-user-self-warning` pattern |
| Monospace URL input | Inline `font-family` | `.form-control--mono` | UI-SPEC + reusable |
| Global JS merge | Add to `app.js` | Dedicated `admin-export.js` | D-14 — load only on export page |

**Key insight:** Phase 38 is assembly of existing CSS primitives plus one small page script — the main risk is reintroducing inline styles via JS or breaking the GET download form contract.

## Common Pitfalls

### Pitfall 1: GET Form Download + Loading State Race

**What goes wrong:** Submit loading state persists indefinitely or resets before download starts.
**Why it happens:** GET form navigation may not unload the page (browser-dependent); no server push for completion (D-26).
**How to avoid:** Implement 30s timeout reset (D-12); do not await download completion in JS.
**Warning signs:** Button stuck on «Generando…» after failed network; user cannot retry without refresh.

### Pitfall 2: Re-Enabling Submit When total==0

**What goes wrong:** 30s timeout removes `disabled` from submit even when `total == 0`.
**Why it happens:** Timeout handler blindly restores button state.
**How to avoid:** Track initial disabled state (`submit.hasAttribute('disabled')` before loading, or check data attribute `data-empty="true"` from Jinja); only re-enable if export was allowed.
**Warning signs:** Empty blog can trigger download attempt after timeout.

### Pitfall 3: Inline Styles via JavaScript

**What goes wrong:** Tests fail `assert 'style=' not in html` — but dynamic JS styles don't appear in initial HTML; however, setting `element.style.*` violates D-06 contract and UI review.
**Why it happens:** Copy-paste from legacy inline script.
**How to avoid:** ClassList toggle only for radio highlight.
**Warning signs:** Code review finds `.style.borderColor` assignments.

### Pitfall 4: Breaking Filter Query Param Names

**What goes wrong:** Export download returns flash warning or empty file.
**Why it happens:** Renaming radio `value` attributes or `name="filter"`.
**How to avoid:** Preserve exact values: `published`, `all`, `drafts` [VERIFIED: admin.py:447–456].
**Warning signs:** Manual export with «Solo borradores» returns redirect with flash.

### Pitfall 5: Fieldset / Label Duplication (a11y)

**What goes wrong:** Screen readers announce «¿Qué posts exportar?» twice.
**Why it happens:** Both `<label>` on form-group and `<legend>` present.
**How to avoid:** Use `<fieldset>` + `<legend>` only; remove standalone label (Pattern 2).
**Warning signs:** a11y audit duplicate label warning.

### Pitfall 6: admin-stats 4-Column Default

**What goes wrong:** 3 stat cards sit in 4-column grid with empty fourth cell.
**Why it happens:** Forgetting `.admin-stats--3` modifier.
**How to avoid:** Always use `admin-stats admin-stats--3` on export page (D-03, UI-SPEC).
**Warning signs:** Visual gap on desktop; test should assert `admin-stats--3`.

### Pitfall 7: CSS Insertion Point

**What goes wrong:** Export CSS inserted before Admin Users or inside EasyMDE block.
**Why it happens:** Wrong append location in app.css.
**How to avoid:** After `/* Admin Users */` (~line 1645) [VERIFIED: app.css].
**Warning signs:** Merge conflicts; section ordering inconsistent.

### Pitfall 8: Filename Preview Format Drift

**What goes wrong:** User expects exact filename from preview; server adds seconds.
**Why it happens:** Client `HHMM` vs server `HHMMSS` — pre-existing [VERIFIED: export.html:181–184 vs admin.py:467].
**How to avoid:** Keep client approximation; UI-SPEC meta text clarifies server generates final timestamp. Do not change server format (D-25).
**Warning signs:** Support question about filename mismatch — acceptable documented behavior.

## Test Strategy

Follow `tests/unit/views/test_admin_dashboard_template.py` and `test_admin_users_template.py` [VERIFIED: codebase].

### Framework

| Property | Value |
|----------|-------|
| Framework | pytest (existing) |
| Config | none — `tests/unit/conftest.py` |
| Fixtures | `logged_in_client`, `app`, `admin_user` |
| Quick run | `pytest tests/unit/views/test_admin_export_template.py -q` |

### Recommended test cases (D-24 + discretion)

| Test | Asserts | Pattern source |
|------|---------|----------------|
| `test_admin_export_has_no_inline_styles` | 200, no `style=`, no `<style>`, no emojis ⬇⚠️ | `test_admin_dashboard_has_no_inline_styles` |
| `test_admin_export_uses_admin_layout` | `admin-stats`, `admin-stats--3`, `Exportar a WordPress`, `Volver al panel`, `export-options` or `export-option`, `Descargar XML para WordPress` | `test_admin_users_uses_admin_layout` |
| `test_admin_export_requires_admin` | non-admin GET → 403 | `test_admin_users_requires_admin` |
| `test_admin_export_includes_external_script` (optional) | `admin-export.js` in HTML, no inline `<script>` block with `updatePreview` | D-15/D-16 |
| `test_admin_export_empty_guard` (optional) | With 0 posts: `admin-export-warning`, submit `disabled` | D-19 — seed no posts |

### Emoji constant for tests

```python
DECORATIVE_EMOJIS = ('⬇', '⚠️', '⚠')  # include plain ⚠ if template uses ASCII variant
```

### Seed helper pattern

For non-empty export page tests, seed a published post like `test_admin_dashboard_template._seed_post` [VERIFIED: test_admin_dashboard_template.py:12–22].

Integration coverage already hits route: `tests/integration/test_functional.py::test_05_admin_pages` includes `/admin/export` [VERIFIED: line 46].

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no (UI-only) | — |
| V3 Session Management | no (unchanged) | Flask-Login |
| V4 Access Control | yes (verify only) | `@admin_required` — test 403 for non-admin |
| V5 Input Validation | no (backend unchanged) | Existing validation in `export_download()` |
| V6 Cryptography | no (UI-only) | — |

### Known Threat Patterns

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Non-admin access to export | Info Disclosure | `@admin_required` returns 403 — regression test required |
| WXR data exfiltration | Info Disclosure | Admin-only route — unchanged; template migration must not leak paths |
| Open redirect via site_url | Tampering | Backend sanitizes/default — unchanged (D-25) |
| CSRF on export download | Spoofing | GET download — no CSRF by design; do not convert to POST without backend change |

## Wave Plan Recommendation (for gsd-planner)

### Plan 38-01 (Wave 1 — CSS + JS stub)

**Files:**
- `static/css/app.css` — append `/* Admin Export */` after Admin Users (~line 1645)
- `static/js/admin-export.js` — IIFE stub with `DOMContentLoaded` noop or full implementation (CSS-only highlight works via `:has()` until wave 2)

**Classes (full inventory from 38-UI-SPEC.md):**
- `.admin-stats--3`
- `.export-options`, `.export-option`, `.export-option__hint`, `.export-option--selected`, `.export-option:has(input:checked)`
- `.form-hint`, `.form-control--mono`
- `.export-preview`, `.export-preview__filename`, `.export-preview__meta`
- `.export-instructions`, `.export-instructions__note`
- `.admin-export-warning`
- `.export-form-actions`

### Plan 38-02 (Wave 2 — Template + JS + Tests)

**Files:**
- `templates/admin/export.html` — full migration per UI-SPEC template structure
- `static/js/admin-export.js` — complete behaviors (radio, preview, loading, timeout)
- `tests/unit/views/test_admin_export_template.py` — regression suite

**Verification commands:**
```bash
! rg 'style=' templates/admin/export.html
! rg '<script>' templates/admin/export.html  # except external src line
pytest tests/unit/views/test_admin_export_template.py -q
```

## Code Examples

### Empty guard + submit disabled (Jinja)

```jinja
{# Source: 38-UI-SPEC.md [VERIFIED: UI-SPEC] #}
{% if total == 0 %}
<div class="admin-export-warning" role="status">
    No hay posts en el blog todavía. Crea al menos uno antes de exportar.
</div>
{% endif %}
<div class="export-form-actions">
    <button type="submit" class="btn btn-primary" id="exportSubmit"
            {% if total == 0 %}disabled{% endif %}>
        Descargar XML para WordPress
    </button>
    <a href="{{ url_for('admin.dashboard') }}" class="btn btn-outline">Cancelar</a>
</div>
```

### External script tag

```jinja
{# Source: 38-UI-SPEC.md D-15 [VERIFIED: UI-SPEC] #}
<script src="{{ url_for('static', filename='js/admin-export.js') }}" defer></script>
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Legacy flex header + «← Posts» | `page_header` + «Volver al panel» | Phase 35+ pattern | Phase 38 applies to export |
| Inline stat cards with semantic colors | `.admin-stat-card` neutral values | Phase 35 dashboard | Export adopts D-03 |
| JS inline style radio highlight | `.export-option--selected` class | Phase 38 (new) | First external page JS file |
| No submit feedback | Button loading + 30s reset | Phase 38 (new) | ROADMAP criterion 2 |
| Emoji in CTAs/warnings | Text-only + CSS emphasis | Phase 33+ | Export removes ⬇⚠️ |

**Deprecated/outdated:**
- `onchange="updatePreview()"` inline handlers — replace with addEventListener
- `id="opt-*"` labels styled via JS — optional; class-based selection preferred

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | 30s timeout sufficient for typical WXR generation | admin-export.js contract | User waits then can retry — acceptable per D-12 |
| A2 | `:has()` supported in target browsers | CSS fallback D-07 | Older browsers lose highlight if JS fails — primary JS path covers |
| A3 | GET form submit does not require CSRF token | Security Domain | Changing to POST would need backend work — out of scope |

## Open Questions

1. **ASSET_VERSION on admin-export.js script tag**
   - What we know: `base.html` uses `v=config.ASSET_VERSION` for cache bust
   - What's unclear: UI-SPEC template omits it
   - Recommendation: Add `v=config.ASSET_VERSION` for consistency (executor discretion)

2. **Optional `aria-live="polite"` on filename preview**
   - What we know: UI-SPEC lists as optional discretion
   - Recommendation: Skip unless a11y audit flags — preview is decorative approximation

## Environment Availability

Step 2.6: SKIPPED (no external dependencies — code/config/CSS/JS/tests only).

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python 3.11+ | pytest, Flask | ✓ | 3.11+ | — |
| pytest | Wave 2 tests | ✓ | (project) | — |
| Flask test client | Template tests | ✓ | 2.3.3+ | — |

## Sources

### Primary (HIGH confidence)
- `templates/admin/export.html` — inline style/JS/emoji inventory
- `views/admin.py` lines 426–477 — export routes, template vars, download behavior
- `static/css/app.css` — reusable classes, insertion point, `.btn:disabled`
- `templates/admin/dashboard.html` — admin-stats reference markup
- `38-CONTEXT.md`, `38-UI-SPEC.md` — locked decisions and component inventory
- `tests/unit/views/test_admin_dashboard_template.py`, `test_admin_users_template.py` — test patterns

### Secondary (MEDIUM confidence)
- `.planning/phases/37-admin-users/37-RESEARCH.md` — wave pattern and RESEARCH format
- `.planning/ROADMAP.md` Phase 38 success criteria

### Tertiary (LOW confidence)
- None — all critical claims verified against codebase

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — no new dependencies; CSS/JS patterns established in repo
- Architecture: HIGH — backend read-only; template vars confirmed; GET form contract verified
- Pitfalls: HIGH — GET download loading behavior documented; filter param names verified

**Research date:** 2026-05-29
**Valid until:** 2026-06-28 (stable CSS/template domain)
