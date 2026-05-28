# Phase 36: Admin Post Form - Context

**Gathered:** 2026-05-28
**Status:** Ready for planning

<domain>
## Phase Boundary

Migrar `admin/post_form.html` a layout admin coherente con fases 32–35: sin `style=` inline en markup estático, modal de posición de imagen estilizado vía CSS, contenedor EasyMDE integrado visualmente sin rediseñar el editor. JS inline mínimo solo donde el comportamiento lo exija (init EasyMDE, upload, toggle modal). Sin cambios backend (`views/admin.py`, ruta upload intacta).

**Scope:** solo `templates/admin/post_form.html` + CSS en `app.css` (+ tests regresión). `users.html`, `export.html` — fases 37–38.

</domain>

<decisions>
## Implementation Decisions

### CSS and layout

- **D-01:** Mover **todo** el bloque `<style>` actual (~95 líneas) a `app.css` en secciones **`/* Post Form */`** y **`/* EasyMDE */`** (o subsección equivalente dentro de Post Form)
- **D-02:** Eliminar **todos** los `style=` del markup estático del template (header, cards, form-groups, img-help, footer acciones)
- **D-03:** Mantener CDN links en template: `easymde.min.css`, `easymde.min.js`, y Font Awesome **según discreción Claude** (D-09) — no extraer a bundler en esta fase
- **D-04:** Reutilizar tokens fase 32 (`--space-*`, `--radius-*`, `--border`, `--surface`, etc.) en nuevas clases post-form

### Page header

- **D-05:** **Claude's discretion** — usar macro `page_header` con título Nuevo post / Editar post + acción Volver, o header equivalente con clases `admin-page-header*`; planner/UI-SPEC elige la variante más coherente con dashboard (fase 35) y profile (fase 34)

### Image position modal

- **D-06:** Modal como **HTML estático** en el template (inicialmente oculto), visible con clase **`.is-open`** (o patrón equivalente en `app.css`); JS **no** crea DOM ni usa `style.cssText` / inline styles
- **D-07:** JS conserva lógica actual: rellenar alt text, insertar markdown con clase `{.left}` etc., cancel/Escape, reemplazar placeholder `![Subiendo imagen...]()`
- **D-08:** **Claude's discretion** — copy de opciones del modal (Sin clase, Centrada, Izquierda, Derecha, Ancho completo) sin emojis Unicode; UI-SPEC define strings exactos

### EasyMDE toolbar icons

- **D-09:** **Claude's discretion** — mantener Font Awesome CDN si es la opción de menor riesgo para toolbar upload/URL, o sustituir por alternativa accesible; **prioridad: funcionalidad upload/preview intacta**
- **D-10:** **Claude's discretion** — eliminar fallbacks CSS que inyectan emojis (`📤` `🖼` en `.fa-upload:before` / `.fa-image:before`); preferir fallback texto o confiar en FA

### Form copy and actions

- **D-11:** **Claude's discretion** — botones acción sin emojis (`💾` `🚀`); copy solo texto coherente con fases 33–35 (Guardar borrador, Publicar, Actualizar y publicar)
- **D-12:** **Claude's discretion** — bloque `img-help`: reescribir sin emojis; puede usar `<details>` colapsable o card de ayuda con clases `.post-form__img-help`
- **D-13:** Patrón v2.0: **prohibidos emojis Unicode** en markup estático y en strings generados por JS del modal (coherente UI-05 + fases 33–35)

### Scope exclusions

- **D-14:** No cambios backend, rutas, upload API, EasyMDE config funcional (toolbar items, autosave, CSRF fetch)
- **D-15:** No rediseñar EasyMDE (toolbar layout, extensiones Markdown) — solo skin/integración visual
- **D-16:** `users.html`, `user_edit.html`, `export.html` — fases 37–38

### Claude's Discretion (summary)

- page_header vs header manual (D-05)
- Modal option labels y descripciones (D-08)
- Font Awesome keep/replace y fallback strategy (D-09, D-10)
- Action button copy exacto (D-11)
- img-help estructura y copy (D-12)
- Nombres clases CSS: `.post-form`, `.post-form__section`, `.img-pos-modal`, etc.
- Tests: `test_post_form_template.py` patrón dashboard fase 35

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project requirements
- `.planning/REQUIREMENTS.md` — UI-05 acceptance criteria
- `.planning/ROADMAP.md` — Phase 36 success criteria
- `.planning/PROJECT.md` — v2.0 constraint (CSS + templates only)

### Prior phase context
- `.planning/phases/32-ui-foundation/32-CONTEXT.md` — design tokens, admin-page-header, form patterns
- `.planning/phases/33-auth-templates/33-CONTEXT.md` — no emojis, JS inline acceptable per template
- `.planning/phases/35-admin-dashboard/35-CONTEXT.md` — page_header, admin scope exclusions

### Implementation targets
- `templates/admin/post_form.html` — current template (~365 lines, inline styles + embedded CSS + JS)
- `static/css/app.css` — destination for Post Form / EasyMDE CSS
- `templates/macros/ui.html` — page_header, empty_state macros
- `tests/unit/views/test_admin_dashboard_template.py` — regression test pattern

### External (CDN — keep in template)
- EasyMDE: `cdn.jsdelivr.net/npm/easymde`
- Font Awesome 6.5.1: `cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free` (pending D-09)

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `page_header` macro — title + optional subtitle + actions slot
- Design tokens and `.card`, `.form-group`, `.btn-*` in `app.css`
- `.admin-page-header*` from phase 32
- Dashboard/profile test pattern: grep no `style=`, no emojis, layout classes

### Established Patterns
- CSS sections by feature comment (`/* Admin Dashboard */`, `/* Profile */`)
- No emojis in UI since phase 33
- Template-only migrations; backend untouched
- CSRF via `<meta name="csrf-token">` + fetch header (existing post_form)

### Integration Points
- `admin.post_new`, `admin.post_edit` render `post_form.html`
- `admin.upload_image` JSON API consumed by `uploadImage()` JS
- EasyMDE autosave uniqueId `post-{id|new}`
- Image float classes `.left`, `.right`, `.center`, `.full` shared with `.post-content` — preserve selectors when moving CSS

</code_context>

<specifics>
## Specific Ideas

- User explicitly chose: all editor CSS → `app.css`; modal → static HTML + `.is-open`
- User deferred copy/icon/header details to Claude — follow 33–35 no-emoji text-only pattern

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>

---

*Phase: 36-admin-post-form*
*Context gathered: 2026-05-28*
