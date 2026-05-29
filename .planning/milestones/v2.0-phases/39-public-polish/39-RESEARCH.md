# Phase 39: Public Polish - Research

**Researched:** 2026-05-29  
**Domain:** Flask/Jinja2 templates + monolithic `app.css` (brand register, zero backend)  
**Confidence:** HIGH

## Summary

La fase 39 es un trabajo **template + CSS** acotado: seis plantillas públicas, ~21 atributos `style=` repartidos en cinco archivos, emojis en `error.html`, y alineación con macros de fase 32 (`page_header`, `empty_state`). El CSS ya define la mayoría de primitivas (`.post-card-*`, `.home-hero`, `.empty-state`, `.form-hint`, tokens `--warning-*`); falta la sección `/* Public */` al final de `app.css`, `.visually-hidden`, utilidades mínimas (`.form-inline`, `.public-*`), y ajustes de metadatos en cards del blog.

**Hallazgos críticos para el planner:**

1. **`page_header` reutiliza clases `.admin-page-header*`** — en contacto el título pasará de ~28px inline a ~1.25em admin salvo override CSS público (recomendado: wrapper + overrides, no cambiar macro en fase 39).
2. **`empty_state` no incluye slot CTA ni texto de icono** — patrón admin dashboard: macro dentro de `.card` + botón hermano debajo (mismo patrón para blog vacío).
3. **`.text-warning` no existe** en `app.css` — rate limit debe usar `.public-rate-limit-card` con tokens `--warning-bg` / `--warning-border` (patrón `.admin-export-warning`).
4. **`index.html` ya está limpio** — solo enhancement CSS de `.home-hero`.
5. **SEO:** bloques `meta` / `structured_data` / `canonical` y macro `responsive_image` están en zonas que no deben tocarse; verificación por grep obligatoria.

**Primary recommendation:** Plan en 3 waves — (1) CSS `/* Public */` + utilidades, (2) blog + contact (mayor densidad inline + macros), (3) errors + post_detail + index — con gate grep SEO y E2E contact tras wave 2.

---

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Visual polish (spacing, typography) | CDN/Static (`app.css`) | Jinja templates | Presentación; sin lógica de negocio |
| Empty/error/contact layout | Jinja templates | CSS layout classes | Markup estructura; estilos en CSS |
| Honeypot visibility | CSS (`.visually-hidden`) | Template `aria-hidden` | Ocultar visualmente sin quitar del DOM |
| SEO meta/JSON-LD | Templates (bloques bloqueados) | — | No modificar en esta fase |
| Form submit / rate limit | API/Backend | — | **Fuera de scope** — solo HTML/CSS |

---

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

#### Blog listing (`blog.html`)
- **D-01:** Mantener layout card imagen 40% + texto 60% (`.post-card-content`); apilado móvil vía CSS existente
- **D-02:** Eliminar flechas decorativas — «Leer →» → «Leer»; paginación sin «←»/«→»
- **D-03:** Metadatos con autor prominente; fecha y vistas en `.text-muted` secundarios; tags/badges conservados
- **D-04:** Empty state vía macro `empty_state` — título «Aún no hay artículos», copy condicional admin/visitante, CTA admin si aplica
- **D-05:** Cero `style=` en cards, metadatos y paginación

#### Error pages (`error.html`, `errors/rate_limit.html`)
- **D-06:** Sustituir emojis por `.empty-state__icon` con código numérico (404, 403, 500)
- **D-07:** Card centrada estrecha ~500px sin inline styles
- **D-08:** Solo CTA primario «Ir al blog» — eliminar `history.back()` y «Página anterior»
- **D-09:** `rate_limit.html`: card tono warning con tokens `--warning-*`; sin código HTTP

#### Contact (`contact.html`)
- **D-10:** `page_header('Contacto', subtitle)` fuera de la card
- **D-11:** Formulario estrecho ~560px centrado
- **D-12:** Hints vía `.form-hint`
- **D-13:** Honeypot `.visually-hidden` + `aria-hidden="true"`

#### Post detail (`post_detail.html`)
- **D-14:** Polish completo — quitar «← Volver al blog»; revisar footer admin
- **D-15:** Toggle publicar: clase utility (`.form-inline`), no `display:inline`
- **D-16:** No modificar bloques SEO ni `.post-content` / `.article-header` salvo inline residual

#### Home (`index.html`)
- **D-17:** Mejorar `.home-hero` (spacing/tipografía); sin cambiar copy
- **D-18:** CTA «Ver todos los artículos» — solo presentación visual

#### CSS architecture
- **D-19:** Extender clases existentes; `.public-*` solo donde no haya patrón
- **D-20:** Sección `/* Public */` al final de `app.css`, tras `/* Admin & Auth */`
- **D-21:** Añadir `.visually-hidden`
- **D-22:** Monolito `app.css` — sin split

#### SEO preservation
- **D-23:** No editar `{% block meta %}`, `{% block structured_data %}`, `{% block canonical %}` en blog/post_detail/contact
- **D-24:** No alterar markup `responsive_image` / `<picture>` ni clases de featured image

### Claude's Discretion

- Valores exactos max-width (error ~500px, contact ~560px)
- Detalle tipográfico del hero enhancement
- Layout exacto metadatos «autor prominente»
- Nombres finales utility (`.form-inline`, `.contact-form-wrap`, `.error-page`)
- Si `page_header` en contact necesita slot de acciones vacío u omitir actions

### Deferred Ideas (OUT OF SCOPE)

- Modal custom o ilustraciones en error pages
- Rediseño layout blog (timeline, grid)
- Dark mode (UI-10)
- Email templates polish (UI-09)
- hreflang / BreadcrumbList JSON-LD (SEO-08/09)

</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| UI-08 | Contact, blog, post detail, index, error y rate_limit pulidos con tokens brand; sin regresión SEO meta/JSON-LD | Inventario inline + clases en `39-UI-SPEC.md`; grep SEO; E2E/integration contact; no tocar bloques SEO ni `responsive_image` |
</phase_requirements>

---

## Inline Style Inventory

Inventario verificado con `rg 'style='` en las seis plantillas objetivo (2026-05-29). **`index.html`: 0 ocurrencias.**

| File | Line | Current inline / issue | Proposed CSS class / action |
|------|------|------------------------|----------------------------|
| `templates/blog.html` | 44 | `margin-bottom: 20px` en `<article class="card mb-2">` | Quitar `style=`; confiar en `.card` + `.mb-2` o añadir `.post-card` con `margin-bottom: var(--space-md)` si se necesitan 20px exactos |
| `templates/blog.html` | 53 | `margin-bottom: 10px` en fila meta superior | `.post-card__meta-row` |
| `templates/blog.html` | 62 | `font-size: 0.82em` en fecha/vistas | `.post-card__meta-secondary` (+ reordenar: autor prominente en fila inferior, fecha/vistas aquí) |
| `templates/blog.html` | 73 | `margin-bottom: 14px` en summary | `.post-card__summary` |
| `templates/blog.html` | 77 | `font-size: 0.85em` en autor | `.post-card__author` (font-weight 600, color `--dark`) |
| `templates/blog.html` | 115 | `font-size: 1.35em; margin-bottom: 8px` en empty h2 | Sustituir bloque manual por macro `empty_state` → `.empty-state__heading` |
| `templates/contact.html` | 10 | h1 tipografía inline | `page_header` macro → `.admin-page-header__title` + override `.public-page-header` si hace falta escala brand |
| `templates/contact.html` | 11 | párrafo intro inline | `page_header` subtitle → `.admin-page-header__subtitle` |
| `templates/contact.html` | 45 | hint `<small>` inline | `.form-hint` en `<p>` o `<small class="form-hint">` |
| `templates/contact.html` | 53 | `display:none` honeypot | `.visually-hidden` |
| `templates/error.html` | 6 | card layout inline | `.public-error-card` |
| `templates/error.html` | 7 | emoji container `font-size: 5em` | `.empty-state__icon` con texto `{{ error_code }}` |
| `templates/error.html` | 14 | h1 error inline | `.public-error-card__title` |
| `templates/error.html` | 15 | mensaje inline | `.public-error-card__message` |
| `templates/error.html` | 17 | flex center inline | `.public-error-card__actions` o utilidades `.flex` + `.justify-center` existentes |
| `templates/errors/rate_limit.html` | 5 | card center + margin-top | `.public-rate-limit-card` |
| `templates/errors/rate_limit.html` | 6 | párrafo inline | `.public-rate-limit-card__message` |
| `templates/post_detail.html` | 72 | `display:inline` en form toggle | `.form-inline` (mirror `.admin-table__inline-form` en admin) |

**Decoración a eliminar (no `style=`, pero in-scope):**

| File | Line | Issue | Action |
|------|------|-------|--------|
| `templates/blog.html` | 81, 91, 107 | Flechas en CTA y paginación | Copy sin flechas (D-02) |
| `templates/post_detail.html` | 68 | «← Volver al blog» | Eliminar enlace o texto sin flecha (D-14: eliminar flecha; enlace opcional si se mantiene «Volver al blog» sin ← — CONTEXT dice eliminar flecha en footer) |
| `templates/error.html` | 8–11 | Emojis | Código numérico en icon box (D-06) |
| `templates/error.html` | 18–19 | CTA «← Inicio» + `history.back()` | Un solo «Ir al blog» (D-08) |

---

## `page_header` on Public Contact (Recommendation)

**Estado actual** [VERIFIED: `templates/macros/ui.html`]: el macro emite siempre:

```1:12:templates/macros/ui.html
{% macro page_header(title, subtitle=None, subtitle_class='') %}
<div class="admin-page-header">
  <div>
    <h1 class="admin-page-header__title">{{ title }}</h1>
    ...
```

**Uso admin:** `{% call page_header(...) %}` con slot de acciones (`templates/admin/dashboard.html`, `export.html`, etc.).

**Conflicto brand vs product:** Contacto hoy usa `h1` a **28px / 600** inline. `admin-page-header__title` es **1.25em** (~20px) — registro **product**, más compacto [VERIFIED: `app.css` L1155–1160].

**Recomendación (prescriptiva, sin cambiar macro en fase 39):**

1. Import: `{% from 'macros/ui.html' import page_header %}`.
2. Estructura contacto:

```jinja
<div class="public-page-header">
  {{ page_header('Contacto', '¿Tienes alguna pregunta...?') }}
</div>
<div class="card public-contact-wrap">
  <form ...>
```

3. CSS en `/* Public */`:

```css
.public-page-header .admin-page-header__title {
    font-size: clamp(1.5rem, 3vw, 1.75rem); /* ~24–28px, alineado DESIGN display/headline */
    font-weight: 600;
}
.public-page-header .admin-page-header__subtitle {
    font-size: 1rem;
    color: var(--text);
    max-width: 36rem;
}
```

4. **No usar `{% call page_header %}`** en contacto — no hay acciones (D-10); macro con parámetros posicionales basta.
5. **No crear macro público duplicado** — contradice reutilización fase 32; override CSS es el cambio mínimo (D-19).

**Confianza:** HIGH para patrón; valores exactos de `clamp` — discretion del implementador.

---

## `empty_state` Macro — Blog Empty (Recommendation)

**Macro actual** [VERIFIED: `templates/macros/ui.html` L15–22]: heading + body; icon fijo «—»; **sin CTA**.

**Patrón establecido en admin** [VERIFIED: `templates/admin/dashboard.html` L148–154]:

```jinja
<div class="card">
    {{ empty_state('Sin posts todavía', 'Crea el primer artículo del blog.') }}
    <p class="text-center mt-2">
        <a href="..." class="btn btn-primary">Crear primer post</a>
    </p>
</div>
```

**Recomendación para `blog.html` `{% else %}`:**

```jinja
{% from 'macros/ui.html' import empty_state %}
...
<div class="card">
  {{ empty_state(
      'Aún no hay artículos',
      'Crea el primer post desde el panel de administración.' if current_user.is_authenticated and current_user.is_admin else 'Vuelve pronto.',
      show_icon=True
  ) }}
  {% if current_user.is_authenticated and current_user.is_admin %}
  <p class="text-center mt-2">
    <a href="{{ url_for('admin.post_new') }}" class="btn btn-primary">Crear primer post</a>
  </p>
  {% endif %}
</div>
```

**Notas:**

- Quitar clase duplicada `empty-state` en wrapper exterior (el macro ya aporta `.empty-state`).
- Icono «Blog» actual → aceptar «—» del macro (coherente fase 32 D-12) **o** ampliar macro con `icon_text` opcional — solo si el usuario insiste; **default: «—»**.
- No envolver macro dentro de otro `.empty-state` manual.

**Metadatos autor prominente (D-03):** Reordenar markup en card — propuesta:

1. Fila superior: badges/tags (`.post-card__meta-row`).
2. `h2.post-title`.
3. Summary (`.post-card__summary`).
4. Fila inferior: `.post-card__author` a la izquierda; fecha/vistas `.post-card__meta-secondary` a la derecha; CTA «Leer» sin flecha.

---

## Standard Stack

### Core (sin nuevas dependencias)

| Asset | Version | Purpose | Why Standard |
|-------|---------|---------|--------------|
| Flask + Jinja2 | 2.3.3+ (repo) | Templates | Stack fijo del proyecto |
| `static/css/app.css` | monolito | Tokens + componentes | DESIGN.md + fase 32 D-01 |
| `templates/macros/ui.html` | — | `page_header`, `empty_state` | Fase 32 D-05–D-08 |
| `templates/macros/images.html` | — | `responsive_image` | SEO/imágenes — no tocar |

### New CSS (fase 39)

Ver tabla completa en `39-UI-SPEC.md` — clases: `.visually-hidden`, `.public-contact-wrap`, `.public-error-card`, `.public-rate-limit-card`, `.form-inline`, `.post-card__*`, enhancement `.home-hero`.

**Ubicación:** Tras línea ~1727 (`export-form-actions`), antes de `@media (max-width: 768px)` **o** después de bloque Admin Export y antes de media queries — cumplir D-20 «después de Admin & Auth». La sección Admin Export termina ~L1727; insertar `/* Public */` ahí [VERIFIED: `app.css` grep secciones].

---

## Architecture Patterns

### System Architecture Diagram

```mermaid
flowchart LR
  subgraph templates [Jinja Templates]
    IDX[index.html]
    BLOG[blog.html]
    POST[post_detail.html]
    CNT[contact.html]
    ERR[error.html]
    RL[rate_limit.html]
  end
  subgraph css [static/css/app.css]
    EXIST[.post-card-* .home-hero .empty-state]
    PUB[/* Public */ .public-* .visually-hidden]
  end
  subgraph locked [Do Not Edit]
    SEO[blocks meta / canonical / JSON-LD]
    IMG[responsive_image macro]
  end
  IDX --> EXIST
  IDX --> PUB
  BLOG --> EXIST
  BLOG --> PUB
  BLOG --> IMG
  POST --> EXIST
  POST --> SEO
  POST --> IMG
  CNT --> PUB
  ERR --> PUB
  RL --> PUB
```

### Anti-Patterns to Avoid

- Editar bloques SEO «solo un poco» — cualquier diff en L11–31 `blog.html` / L9–26 `post_detail.html` es regresión de criterio ROADMAP.
- Sustituir `responsive_image` por `<img>` simple.
- `display:none` en honeypot sin `.visually-hidden` — peor para lectores de pantalla que patrón sr-only.
- Duplicar `.empty-state` anidado dentro de macro + wrapper manual.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Error page layout | Inline styles por código HTTP | `.public-error-card` + `.empty-state__icon` | Consistencia fase 32 |
| Honeypot hide | `style="display:none"` | `.visually-hidden` | WCAG / bots |
| Page title contact | `<h1 style=...>` | `page_header` + CSS override | Macro ya existe |
| Warning rate limit | Clase `.text-warning` inexistente | `.public-rate-limit-card` con `--warning-*` | [VERIFIED: no `.text-warning` in app.css] |
| Inline publish form | `style="display:inline"` | `.form-inline` / `.admin-table__inline-form` pattern | Ya hay precedente admin |

---

## Common Pitfalls

### Pitfall 1: SEO block accidental edit
**What goes wrong:** Reformat Jinja en `{% block meta %}` y romper OG/Twitter/JSON-LD.  
**How to avoid:** Grep gate antes/después; no abrir esos bloques en PR.  
**Warning signs:** Diff en `og:title`, `application/ld+json`, `canonical`.

### Pitfall 2: Featured image regression
**What goes wrong:** Cambiar clase `post-featured-image` o estructura `<picture>`.  
**How to avoid:** No editar llamada `{{ responsive_image(...) }}` ni `templates/macros/images.html`.

### Pitfall 3: Contact honeypot still focusable
**What goes wrong:** `.visually-hidden` mal copiado; tab focus en campo trampa.  
**How to avoid:** Mantener `tabindex=-1` en campo (WTForms); `aria-hidden="true"` en contenedor.

### Pitfall 4: page_header shrinks contact title
**What goes wrong:** Título contacto más pequeño que antes.  
**How to avoid:** Overrides `.public-page-header` documentados arriba.

### Pitfall 5: E2E contact breaks after DOM change
**What goes wrong:** Selectors Playwright por estructura antigua.  
**How to avoid:** E2E usa labels (`get_by_label`) — bajo riesgo [VERIFIED: `test_contact_form.py`]; ejecutar suite tras contact.

---

## Code Examples

### Error page (numeric icon, single CTA)

```jinja
{# templates/error.html — pattern; no SEO blocks #}
<div class="card public-error-card">
    <div class="empty-state__icon" aria-hidden="true">{{ error_code }}</div>
    <h1 class="public-error-card__title">Error {{ error_code }}</h1>
    <p class="public-error-card__message">{{ error_message }}</p>
    <a href="{{ url_for('main.blog') }}" class="btn btn-primary">Ir al blog</a>
</div>
```

### Honeypot

```jinja
<div class="visually-hidden" aria-hidden="true">
    {{ form.website(tabindex=-1, autocomplete='off') }}
</div>
```

### `.visually-hidden` (sr-only)

```css
/* Source: WCAG sr-only pattern [CITED: W3C technique visually hidden] */
.visually-hidden {
    position: absolute;
    width: 1px;
    height: 1px;
    padding: 0;
    margin: -1px;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    white-space: nowrap;
    border: 0;
}
```

---

## Test Files to Run (E2E Contact + Smoke)

| Command | Scope | When |
|---------|-------|------|
| `.venv/bin/pytest -o addopts="-ra" -m e2e tests/e2e/test_contact_form.py -v` | E2E contacto (Playwright) | Tras `contact.html` |
| `.venv/bin/pytest -o addopts="-ra" -m e2e tests/e2e/test_smoke_home.py -v` | Home smoke | Tras `index.html` / hero CSS |
| `.venv/bin/pytest -o addopts="-ra" -m e2e tests/e2e/ -v` | Suite E2E completa | Pre phase gate |
| `.venv/bin/pytest tests/integration/test_contact.py -v` | POST contacto + CSRF + mail mock | Tras contact (rápido, sin browser) |

**Prerequisito E2E:** `playwright install chromium` [VERIFIED: README.md L295–308].

**Archivos clave:**

- `tests/e2e/test_contact_form.py` — flujo éxito `/contacto`
- `tests/e2e/conftest.py` — `live_server`, CSRF on, `clear_rate_limits`
- `tests/integration/test_contact.py` — integración sin browser

---

## Risk: SEO Regression Prevention (Grep Checks)

Ejecutar desde raíz del repo **antes y después** de la fase. Criterio: cero diff en bloques SEO; cero cambios en macro imágenes.

```bash
# 1. Sin style= en plantillas objetivo (criterio ROADMAP 1)
rg 'style=' templates/blog.html templates/contact.html templates/error.html \
  templates/index.html templates/post_detail.html templates/errors/rate_limit.html

# 2. Bloques SEO presentes e intactos (comparar con git show HEAD:... si hay duda)
rg -n 'block (meta|structured_data|canonical)' templates/blog.html templates/post_detail.html templates/contact.html

# 3. responsive_image sin cambios en blog
rg -n 'responsive_image' templates/blog.html templates/macros/images.html

# 4. Sin emojis en error
rg '[\x{1F300}-\x{1F9FF}]' templates/error.html || rg '🔍|🔒|⚠️|❌' templates/error.html

# 5. JSON-LD / OG aún presentes (smoke de contenido, no diff)
rg 'application/ld\+json|og:title|twitter:card' templates/blog.html templates/post_detail.html

# 6. Clase featured image en macro
rg 'post-featured-image' templates/macros/images.html templates/blog.html
```

**Regla de oro:** Si `git diff` toca líneas dentro de `{% block meta %}`, `{% block structured_data %}`, `{% block canonical %}` en blog/post_detail/contact → **revertir** esas hunks.

---

## Wave Grouping Recommendation (for PLAN.md)

| Wave | Tasks | Rationale | Verify |
|------|-------|-----------|--------|
| **Wave 1** | Añadir `/* Public */` en `app.css`: `.visually-hidden`, `.public-*`, `.post-card__*`, `.form-inline`, `.home-hero` enhancement | Desbloquea todas las plantillas; un commit CSS atómico | Lint visual manual; `rg 'visually-hidden' static/css/app.css` |
| **Wave 2** | `blog.html` + `contact.html` | Mayor recuento inline + macros; E2E contact depende de contact | Grep sin `style=`; `pytest -m e2e test_contact_form`; `test_contact.py` |
| **Wave 3** | `error.html` + `errors/rate_limit.html` | Misma familia visual; sin SEO | Grep emojis; render 404/429 manual |
| **Wave 4** | `post_detail.html` + `index.html` | Menor superficie; post_detail tiene SEO blocks adyacentes — cuidado | Grep SEO blocks; smoke home E2E |

**Paralelización:** Waves 3 y 4 podrían fusionarse si el executor es único (bajo acoplamiento). No paralelizar wave 1 con 2+.

---

## State of the Art

| Old Approach | Current Approach | Impact |
|--------------|------------------|--------|
| Inline styles en público | Clases `/* Public */` + utilidades | Mantenibilidad |
| Emojis en errores | `.empty-state__icon` + código HTTP | Alineado fase 32 D-11 |
| CTAs con flechas | Texto plano | Coherencia fases 35–38 admin |
| `display:none` honeypot | `.visually-hidden` | Mejor a11y |

---

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Override `.public-page-header` restaura escala ~28px sin cambiar macro | page_header | Título contacto demasiado pequeño |
| A2 | Icono empty blog «—» es aceptable vs «Blog» | empty_state | Pérdida de contexto visual menor |
| A3 | Eliminar enlace «Volver al blog» entero (no solo flecha) cumple D-14 | post_detail | Usuario pierde navegación secundaria — CONTEXT dice «eliminar flecha»; planner puede conservar enlace sin «←» |

---

## Open Questions

1. **¿Extender macro `empty_state` con `icon_text` y/o CTA opcional?**
   - What we know: Dashboard usa CTA externo; funciona.
   - Recommendation: **No extender macro** en fase 39; patrón card + macro + botón.

2. **¿Mantener enlace «Volver al blog» sin flecha en post_detail?**
   - D-14: «eliminar flecha «← Volver al blog»» — interpretación mínima: quitar `←`; interpretación amplia: quitar bloque izquierdo.
   - Recommendation: Eliminar solo carácter flecha; si se busca footer más limpio, quitar enlace completo (admin ya tiene Editar en header).

---

## Environment Availability

**Step 2.6: SKIPPED** — fase solo código/CSS; sin dependencias externas nuevas. Python 3.11+ venv y Playwright ya documentados en README para verificación.

---

## Security Domain

Fase sin cambios backend. Controles aplicables:

| ASVS | Applies | Mitigation |
|------|---------|------------|
| V5 Input Validation | No change | Backend sin tocar |
| V9 Communication | No change | Honeypot sigue en DOM; `.visually-hidden` no debilita anti-spam |
| V13 API | N/A | — |

**Honeypot:** No usar solo `visibility:hidden` sin patrón sr-only completo; no quitar `aria-hidden` del wrapper.

---

## Sources

### Primary (HIGH confidence)
- `templates/*.html` — inventario inline y estructura actual
- `static/css/app.css` — clases existentes, tokens warning, ausencia `.text-warning` / `.visually-hidden`
- `templates/macros/ui.html` — API macros
- `.planning/phases/39-public-polish/39-CONTEXT.md`, `39-UI-SPEC.md`
- `.planning/REQUIREMENTS.md` — UI-08
- `tests/e2e/test_contact_form.py`, `tests/integration/test_contact.py`

### Secondary (MEDIUM confidence)
- `DESIGN.md` — registro brand, tipografía
- `.planning/phases/32-ui-foundation/32-CONTEXT.md` — monolito CSS, macros
- `README.md` — comandos pytest E2E

### Tertiary
- WCAG sr-only pattern — citado para `.visually-hidden`; validar en implementación

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — repo verificado
- Architecture: HIGH — scope acotado templates/CSS
- Pitfalls: HIGH — grep + patrones fase 32/38

**Research date:** 2026-05-29  
**Valid until:** 2026-06-29 (estable)

---

## RESEARCH COMPLETE

**Phase:** 39 - Public Polish  
**Confidence:** HIGH

### Key Findings
- 21 `style=` en 5 plantillas; `index.html` ya limpio
- `page_header` usa clases admin — requiere wrapper `.public-page-header` + override CSS
- `empty_state` + CTA hermano (patrón dashboard) para blog vacío
- `.text-warning` no existe; usar tokens `--warning-*` en `.public-rate-limit-card`
- Gates: grep SEO + E2E/integration contact

### File Created
`.planning/phases/39-public-polish/39-RESEARCH.md`

### Ready for Planning
Research complete. Planner can now create PLAN.md files.
