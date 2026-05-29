# Phase 39: Public Polish - Pattern Map

**Mapped:** 2026-05-29
**Files analyzed:** 7 (new/modified)
**Analogs found:** 7 / 7

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `static/css/app.css` | config | transform | `static/css/app.css` (Admin Export append, phase 38) | exact |
| `templates/blog.html` | component | request-response | `templates/blog.html` + `templates/admin/dashboard.html` (empty_state) | exact |
| `templates/contact.html` | component | request-response | `templates/contact.html` + `templates/admin/dashboard.html` (`page_header`) | exact |
| `templates/error.html` | component | request-response | `templates/auth/pending.html` + `templates/error.html` (structure) | exact |
| `templates/errors/rate_limit.html` | component | request-response | `.admin-export-warning` / `.admin-user-self-warning` in `app.css` | role-match |
| `templates/post_detail.html` | component | request-response | `templates/post_detail.html` + `.admin-table__inline-form` | exact |
| `templates/index.html` | component | request-response | `templates/index.html` + `.home-hero` in `app.css` | exact |

**Read-only (no changes):** `views/*`, `models/*`, `templates/macros/images.html` (`responsive_image`), SEO blocks in blog/post_detail/contact.

## Pattern Assignments

### `static/css/app.css` (config, transform)

**Analog:** Phase 38 Admin Export section append — insert `/* Public */` after Admin Export block, **before** global `@media (max-width: 768px)`.

**Insertion point** — after `.export-form-actions`, before responsive nav media query:

```1721:1728:static/css/app.css
.export-form-actions {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-sm);
    align-items: center;
}

@media (max-width: 768px) {
```

**Section comment pattern** (phase 38):

```1590:1593:static/css/app.css
/* Admin Export */
.admin-stats--3 {
    grid-template-columns: repeat(3, 1fr);
```

**Reuse — extend, do not duplicate:**

| Class | Lines | Phase 39 usage |
|-------|-------|----------------|
| `.home-hero`, `.home-hero h1` | 306–317 | Enhance spacing/typography in `/* Public */` (D-17) |
| `.empty-state`, `.empty-state__icon`, `.empty-state__heading` | 319–352 | Error pages; macro blog empty |
| `.post-card-content`, `.post-featured-image`, `.post-card-text` | 607–624 | Blog listing layout — **unchanged** (D-01) |
| `.pagination` | 549–566 | Template copy only — remove arrows |
| `.form-hint` | 1652–1657 | Contact message hint (D-12) |
| `.flex`, `.text-muted`, `.mb-2`, `.mt-2`, `.text-center` | 588–605 | Replace inline spacing in blog |
| `.admin-table__inline-form` | 1142–1144 | Mirror as `.form-inline` in Public section (D-15) |

**Warning card tokens** — copy for `.public-rate-limit-card` (no `.text-warning` in repo):

```1710:1718:static/css/app.css
.admin-export-warning {
    background: var(--warning-bg);
    border: 1px solid var(--warning-border);
    border-radius: var(--radius-md);
    padding: var(--space-md);
    margin-bottom: var(--space-lg);
    font-size: 0.875em;
    color: var(--warning-text);
    line-height: 1.5;
}
```

**New classes to append in `/* Public */`** (from `39-UI-SPEC.md` — wave 1):

- `.visually-hidden` (sr-only; D-21)
- `.public-page-header` + overrides for `.admin-page-header__title` / `__subtitle` (contact brand scale)
- `.public-contact-wrap` (max-width 560px)
- `.public-error-card`, `.public-error-card__title`, `.public-error-card__message`
- `.public-rate-limit-card`, `.public-rate-limit-card__message`
- `.form-inline` (same rule as `.admin-table__inline-form`)
- `.post-card__meta-row`, `.post-card__meta-secondary`, `.post-card__author`, `.post-card__summary`
- `.home-hero` enhancement block (padding/margin tokens only)

**Do not insert** inside Admin Dashboard/Users blocks or before EasyMDE.

---

### `templates/blog.html` (component, request-response)

**Analog:** Current `blog.html` (card loop + pagination) + `templates/admin/dashboard.html` empty branch (macro + CTA sibling)

**SEO blocks — DO NOT EDIT** (lines 7–31):

```7:31:templates/blog.html
{% block canonical %}
<link rel="canonical" href="{{ absolute_url(url_for('main.blog')) }}">
{% endblock %}

{% block meta %}
{% set listing_title = site_meta_title() %}
...
{% endblock %}

{% block structured_data %}
{% if posts.page == 1 %}
<script type="application/ld+json">{{ site_listing_json_ld() | tojson }}</script>
{% endif %}
{% endblock %}
```

**responsive_image — preserve call exactly** (lines 46–47):

```46:47:templates/blog.html
            {% if post.featured_image_url %}
            {{ responsive_image(post.featured_image_url, alt=post.title) }}
```

**Imports to add** (dashboard pattern):

```1:2:templates/admin/dashboard.html
{% extends "base.html" %}
{% from 'macros/ui.html' import page_header, empty_state %}
```

For blog: `{% from 'macros/ui.html' import empty_state %}` only (no page_header on listing).

**Card layout — keep structure, strip inline styles** (lines 44–84):

```44:84:templates/blog.html
    <article class="card mb-2" style="margin-bottom: 20px;">
        <div class="post-card-content">
            ...
                <div class="flex items-center justify-between" style="margin-bottom: 10px;">
                    ...
                    <span class="text-muted" style="font-size: 0.82em;">
                        {{ post.published_at.strftime('%d %b %Y') if post.published_at else '' }}
                        · {{ post.view_count }} vista{{ 's' if post.view_count != 1 else '' }}
                    </span>
                </div>
                ...
                <p class="text-muted" style="margin-bottom: 14px;">{{ post.summary }}</p>
                ...
                    <span class="text-muted" style="font-size: 0.85em;">
                        Por {{ post.author.full_name if post.author else 'Autor desconocido' }}
                    </span>
                    <a href="..." class="btn btn-outline btn-sm">Leer →</a>
```

**Target markup changes (D-02, D-03, D-05):**

1. Remove all `style=`; use `.post-card__meta-row`, `.post-card__meta-secondary`, `.post-card__author`, `.post-card__summary`.
2. Reorder meta (D-03): row 1 = badges; `h2.post-title`; summary; row 2 = `.post-card__author` (prominent) + date/views `.post-card__meta-secondary` + CTA `Leer` (no `→`).
3. Article wrapper: `class="card mb-2"` only (or optional `.post-card` if 20px margin needed).

**Pagination — remove decorative arrows** (lines 88–108):

```91:107:templates/blog.html
        <a href="{{ url_for('main.blog', page=posts.prev_num) }}">← Anterior</a>
        ...
        <a href="{{ url_for('main.blog', page=posts.next_num) }}">Siguiente →</a>
```

Target copy: `Anterior` / `Siguiente` (`.pagination` CSS unchanged).

**Empty state — dashboard pattern** (lines 148–154):

```148:154:templates/admin/dashboard.html
{% else %}
<div class="card">
    {{ empty_state('Sin posts todavía', 'Crea el primer artículo del blog.') }}
    <p class="text-center mt-2">
        <a href="{{ url_for('admin.post_new') }}" class="btn btn-primary">Crear primer post</a>
    </p>
</div>
{% endif %}
```

**Replace blog `{% else %}`** (lines 112–126) — remove manual `.empty-state` duplicate + inline h2:

```112:126:templates/blog.html
{% else %}
    <div class="card empty-state">
        <div class="empty-state__icon" aria-hidden="true">Blog</div>
        <h2 class="page-title" style="font-size: 1.35em; margin-bottom: 8px;">Aún no hay artículos</h2>
        ...
    </div>
{% endif %}
```

Target:

```jinja
{% else %}
<div class="card">
  {{ empty_state(
      'Aún no hay artículos',
      'Crea el primer post desde el panel de administración.' if current_user.is_authenticated and current_user.is_admin else 'Vuelve pronto.'
  ) }}
  {% if current_user.is_authenticated and current_user.is_admin %}
  <p class="text-center mt-2">
    <a href="{{ url_for('admin.post_new') }}" class="btn btn-primary">Crear primer post</a>
  </p>
  {% endif %}
</div>
{% endif %}
```

Macro supplies `.empty-state` wrapper — **do not** nest `class="card empty-state"` on outer div.

**Delete list:** 5× `style=`, `Leer →`, `← Anterior`, `Siguiente →`, manual empty icon «Blog».

---

### `templates/contact.html` (component, request-response)

**Analog:** `templates/contact.html` (form contract) + `page_header` from `templates/macros/ui.html` + `.form-hint` from `app.css`

**Canonical block — preserve** (lines 4–6):

```4:6:templates/contact.html
{% block canonical %}
<link rel="canonical" href="{{ absolute_url(url_for('main.contact')) }}">
{% endblock %}
```

**Header refactor** (lines 8–13 → page_header outside card):

Current:

```8:13:templates/contact.html
<div class="card">
    <h1 style="font-size: 28px; font-weight: 600; color: var(--dark); margin-bottom: 8px;">Contacto</h1>
    <p style="font-size: 16px; color: var(--text); margin-bottom: 24px;">
        ¿Tienes alguna pregunta o sugerencia? Escríbenos y te responderemos lo antes posible.
    </p>
```

Target structure (D-10, D-11):

```jinja
{% from 'macros/ui.html' import page_header %}

<div class="public-page-header">
  {{ page_header('Contacto', '¿Tienes alguna pregunta o sugerencia? Escríbenos y te responderemos lo antes posible.') }}
</div>
<div class="card public-contact-wrap">
  <form method="post" class="contact-form" novalidate>
```

**No `{% call page_header %}`** — no action buttons (D-10).

**Form groups — preserve WTForms contract** (lines 15–40):

```15:24:templates/contact.html
    <form method="post" class="contact-form" novalidate>
        {{ form.hidden_tag() }}

        <div class="form-group">
            {{ form.name.label }}
            {{ form.name(class_='', placeholder='Tu nombre', required=True, minlength=2, maxlength=100) }}
```

**Hint pattern** — replace inline `<small>` (lines 45–47):

```45:47:templates/contact.html
            <small style="display: block; color: var(--text-light); font-size: 14px; margin-top: 4px;">
                Mínimo 10 caracteres
            </small>
```

Target:

```jinja
<p class="form-hint">Mínimo 10 caracteres</p>
```

Reference:

```1652:1657:static/css/app.css
.form-hint {
    font-size: 0.875em;
    color: var(--text-muted);
    margin-top: var(--space-xs);
    line-height: 1.4;
}
```

**Honeypot** (lines 53–55):

```53:55:templates/contact.html
        <div style="display:none;" aria-hidden="true">
            {{ form.website(tabindex=-1, autocomplete='off') }}
        </div>
```

Target:

```jinja
<div class="visually-hidden" aria-hidden="true">
    {{ form.website(tabindex=-1, autocomplete='off') }}
</div>
```

**CSS override for brand title** (in `/* Public */` — discretion on exact clamp):

```css
.public-page-header .admin-page-header__title {
    font-size: clamp(1.5rem, 3vw, 1.75rem);
    font-weight: 600;
}
.public-page-header .admin-page-header__subtitle {
    font-size: 1rem;
    color: var(--text);
    max-width: 36rem;
}
```

**Delete list:** 4× `style=` on h1, intro p, hint, honeypot wrapper.

---

### `templates/error.html` (component, request-response)

**Analog:** `templates/auth/pending.html` (numeric/icon box) + current `error.html` (error_code variable)

**Icon box pattern** (pending.html lines 6–7):

```6:7:templates/auth/pending.html
  <div class="card text-center">
    <div class="empty-state__icon" aria-hidden="true">—</div>
```

**Existing empty-state icon CSS** (use for HTTP code, not emoji):

```324:338:static/css/app.css
.empty-state__icon {
    width: 3rem;
    height: 3rem;
    margin: 0 auto 16px;
    border-radius: 12px;
    border: 1px dashed var(--border);
    background: var(--light);
    display: grid;
    place-items: center;
    color: var(--text-muted);
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
}
```

Override in `.public-error-card .empty-state__icon` for readable numeric code (UI-SPEC: `font-size: 1.25rem`).

**Current anti-patterns to remove** (lines 6–20):

```6:20:templates/error.html
<div class="card text-center" style="padding: 60px 20px; max-width: 500px; margin: 40px auto;">
    <div style="font-size: 5em; margin-bottom: 16px;">
        {% if error_code == 404 %}🔍
        {% elif error_code == 403 %}🔒
        ...
    <div class="flex gap-2" style="justify-content: center; flex-wrap: wrap;">
        <a href="{{ url_for('main.blog') }}" class="btn btn-primary">← Inicio</a>
        <button onclick="history.back()" class="btn btn-outline">Página anterior</button>
```

**Target** (D-06–D-08):

```jinja
<div class="card public-error-card">
    <div class="empty-state__icon" aria-hidden="true">{{ error_code }}</div>
    <h1 class="public-error-card__title">Error {{ error_code }}</h1>
    <p class="public-error-card__message">{{ error_message }}</p>
    <a href="{{ url_for('main.blog') }}" class="btn btn-primary">Ir al blog</a>
</div>
```

Single CTA — no `history.back()`, no secondary outline, no `←` in label.

**Delete list:** 5× `style=`, 4 emoji branches, flex action row, second button.

---

### `templates/errors/rate_limit.html` (component, request-response)

**Analog:** `.admin-export-warning` token pattern + narrow centered card like `.public-error-card`

**Current** (lines 5–8):

```5:8:templates/errors/rate_limit.html
<div class="card" style="text-align: center; margin-top: 32px;">
    <p style="font-size: 16px; color: var(--text); margin: 0;">
        Has enviado demasiados mensajes. Inténtalo de nuevo en una hora.
    </p>
```

**Target** (D-09):

```jinja
<div class="card public-rate-limit-card">
    <p class="public-rate-limit-card__message">
        Has enviado demasiados mensajes. Inténtalo de nuevo en una hora.
    </p>
</div>
```

**CSS pattern** (mirror warning tokens — centered, no HTTP code):

```css
.public-rate-limit-card {
    max-width: 500px;
    margin: var(--space-xl) auto 0;
    text-align: center;
    border-color: var(--warning-border, var(--border));
    background: var(--warning-bg, var(--surface));
}
```

**Do not use** `.text-warning` — class does not exist in `app.css`.

---

### `templates/post_detail.html` (component, request-response)

**Analog:** Current template (article structure clean) + `.admin-table__inline-form` for toggle form

**SEO blocks — DO NOT EDIT** (lines 5–26):

```5:26:templates/post_detail.html
{% block canonical %}
...
{% block meta %}
...
{% block structured_data %}
<script type="application/ld+json">{{ post_blogposting_json_ld(post) | tojson }}</script>
{% endblock %}
```

**Article header — already polished** (lines 30–60) — no structural change:

```30:60:templates/post_detail.html
<article>
    <header class="article-header">
        ...
        <div class="article-meta">
            <span>Por <strong>{{ post.author.full_name if post.author else 'Autor' }}</strong></span>
```

**Post content — do not touch** (lines 62–64):

```62:64:templates/post_detail.html
    <div class="card post-content">
        {{ post.content | markdown | safe }}
    </div>
```

**Footer — remove arrow, inline form** (lines 67–79):

```67:79:templates/post_detail.html
<div class="flex items-center justify-between mt-3">
    <a href="{{ url_for('main.blog') }}" class="btn btn-outline btn-sm">← Volver al blog</a>
    {% if current_user.is_authenticated and current_user.is_admin %}
    <div class="flex gap-2">
        ...
        <form method="POST" action="{{ url_for('admin.post_toggle', post_id=post.id) }}" style="display:inline;">
            <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
```

**Target (D-14, D-15):**

- Option A (minimal D-14): `Volver al blog` without `←`.
- Option B (cleaner footer): remove left link entirely — admin has Editar in header (RESEARCH open question; default A).

```jinja
<form method="POST" action="{{ url_for('admin.post_toggle', post_id=post.id) }}" class="form-inline">
```

Mirror:

```1142:1144:static/css/app.css
.admin-table__inline-form {
    display: inline;
}
```

Add `.form-inline { display: inline; }` in `/* Public */` if not reusing admin class on public page (prefer dedicated `.form-inline` per D-19).

**Delete list:** 1× `style=`, `←` in footer link (or whole link per discretion).

---

### `templates/index.html` (component, request-response)

**Analog:** Current `index.html` — **zero** `style=` today; CSS-only wave

**Current markup** (preserve copy — D-17, D-18):

```5:10:templates/index.html
{% block content %}
<div class="home-hero">
    <h1>Bienvenido al blog</h1>
    <p class="text-muted">Artículos, notas y reflexiones</p>
    <a href="{{ url_for('main.blog') }}" class="btn btn-primary mt-2">Ver todos los artículos</a>
</div>
{% endblock %}
```

**Enhance via `/* Public */` only** — extend `.home-hero` (do not duplicate base block at L306–317):

```306:317:static/css/app.css
.home-hero {
    text-align: center;
    margin-bottom: 40px;
    padding: 24px 0 8px;
}

.home-hero h1 {
    font-size: clamp(1.85rem, 4vw, 2.35rem);
    color: var(--dark);
    margin-bottom: 8px;
    letter-spacing: -0.02em;
}
```

UI-SPEC enhancement example:

```css
.home-hero {
    padding: var(--space-xl) 0 var(--space-md);
    margin-bottom: var(--space-xl);
}
```

**No template diff required** unless planner adds wrapper class — default: CSS-only.

---

## Shared Patterns

### page_header macro (contact only)
**Source:** `templates/macros/ui.html`
**Apply to:** `contact.html` with `.public-page-header` wrapper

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

### empty_state macro + sibling CTA
**Source:** `templates/macros/ui.html`, `templates/admin/dashboard.html`
**Apply to:** `blog.html` empty branch

```15:22:templates/macros/ui.html
{% macro empty_state(heading, body, show_icon=True) %}
<div class="empty-state">
  {% if show_icon %}
  <div class="empty-state__icon" aria-hidden="true">—</div>
  {% endif %}
  <h2 class="empty-state__heading">{{ heading }}</h2>
  <p class="empty-state__body">{{ body }}</p>
</div>
{% endmacro %}
```

### responsive_image macro (read-only)
**Source:** `templates/macros/images.html`
**Apply to:** `blog.html` only — no edits to macro or `post-featured-image` class

```1:13:templates/macros/images.html
{% macro responsive_image(jpeg_url, alt='', css_class='post-featured-image', loading='lazy', width='400', height='300') %}
  ...
    <picture>
      ...
      <img src="{{ jpeg_url }}" alt="{{ alt }}" class="{{ css_class }}" loading="{{ loading }}" width="{{ width }}" height="{{ height }}">
```

### SEO block lock
**Apply to:** `blog.html`, `post_detail.html`, `contact.html`

Do not modify lines inside `{% block meta %}`, `{% block structured_data %}`, `{% block canonical %}`.

### No decorative arrows in CTAs
**Source:** Phase 38 admin export / dashboard CTAs
**Apply to:** `blog.html` pagination and «Leer»; `post_detail.html` footer; `error.html` CTA

### Warning surface tokens
**Source:** `.admin-export-warning` in `app.css`
**Apply to:** `.public-rate-limit-card`

### Inline form display
**Source:** `.admin-table__inline-form`
**Apply to:** `.form-inline` on `post_detail.html` toggle form

### Regression verification (no new test file in phase scope)
**Source:** `tests/unit/views/test_auth_templates.py`, `tests/e2e/test_contact_form.py`

```21:27:tests/unit/views/test_auth_templates.py
def test_auth_pages_have_no_inline_styles(app, path: str) -> None:
    ...
    assert 'style=' not in html
```

```9:16:tests/e2e/test_contact_form.py
def test_contact_form_success(page: Page, mail_capture: list) -> None:
    page.goto('/contacto')
    page.get_by_label('Nombre').fill('Visitante E2E')
    ...
    page.get_by_role('button', name='Enviar mensaje').click()
```

Run after contact wave — labels unchanged, honeypot class swap low risk.

### Four-wave plan structure
**Source:** `39-RESEARCH.md` wave grouping
**Apply to:** PLAN.md — Wave 1 CSS → Wave 2 blog+contact → Wave 3 errors → Wave 4 post_detail+index

---

## No Analog Found

| File | Role | Data Flow | Reason |
|------|------|-----------|--------|
| — | — | — | All phase 39 files have direct or partial analogs |

**Partial analog notes:**

| Need | Closest existing | Gap |
|------|------------------|-----|
| Brand-scale contact title via `page_header` | `.admin-page-header__title` (1.25em) | Requires `.public-page-header` CSS override — not a new macro |
| Rate limit warning tone | `.admin-export-warning` | Centered card layout + no HTTP icon — new `.public-rate-limit-card` |
| `.visually-hidden` | None in repo | Standard sr-only snippet in UI-SPEC / RESEARCH |
| Public template unit tests | `test_auth_templates.py` | Optional planner addition — not in phase file list |

---

## Metadata

**Analog search scope:** `templates/`, `templates/macros/`, `templates/errors/`, `static/css/app.css`, `tests/unit/views/`, `tests/e2e/`
**Files scanned:** 18
**Pattern extraction date:** 2026-05-29

**Pre-migration debt (preserve behavior, remove presentation debt):**

| File | `style=` count | Emojis / arrows | Other |
|------|----------------|-----------------|-------|
| `blog.html` | 5 | `Leer →`, `← Anterior`, `Siguiente →` | Manual empty state vs macro |
| `contact.html` | 4 | — | Honeypot `display:none` |
| `error.html` | 5 | 🔍🔒⚠️❌ | `history.back()`, dual CTAs |
| `errors/rate_limit.html` | 2 | — | — |
| `post_detail.html` | 1 | `← Volver al blog` | — |
| `index.html` | 0 | — | Hero CSS-only |
| `app.css` | — | — | Add `/* Public */` ~25 rules |

**Verification commands (post-implementation):**

```bash
rg 'style=' templates/blog.html templates/contact.html templates/error.html \
  templates/index.html templates/post_detail.html templates/errors/rate_limit.html

rg -n 'block (meta|structured_data|canonical)' templates/blog.html templates/post_detail.html templates/contact.html

rg 'responsive_image' templates/blog.html templates/macros/images.html

rg '🔍|🔒|⚠️|❌' templates/error.html

.venv/bin/pytest -o addopts="-ra" -m e2e tests/e2e/test_contact_form.py -v
.venv/bin/pytest tests/integration/test_contact.py -v
```

---

*Phase: 39-public-polish*
