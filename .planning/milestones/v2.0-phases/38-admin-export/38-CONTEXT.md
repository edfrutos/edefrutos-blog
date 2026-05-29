# Phase 38: Admin Export - Context

**Gathered:** 2026-05-29
**Status:** Ready for planning

<domain>
## Phase Boundary

Migrar `admin/export.html` a layout admin coherente con fases 32–37: `page_header`, stats reutilizables, formulario de exportación WXR accesible, estados loading en submit, JS externo. Sin `style=` inline, sin emojis. Solo templates + CSS + `static/js/admin-export.js` (+ tests regresión). Sin cambios backend (`views/admin.py` intacto — usar variables existentes `total`, `published`, `drafts`).

**Scope:** `export.html` + CSS en `app.css` + `static/js/admin-export.js`. Sin cambios en `utils/wxr.py` ni rutas `/export` / `/export/download`.

</domain>

<decisions>
## Implementation Decisions

### Header and stats

- **D-01:** **`page_header('Exportar a WordPress', subtitle)`** — subtitle describe formato WXR 1.2 (copy actual del párrafo intro, sin cambiar significado)
- **D-02:** Acción header: **Volver al panel** → `admin.dashboard` (sin flecha ← decorativa; coherente fases 35–37)
- **D-03:** Fila de stats reutiliza **`.admin-stats`** + **`.admin-stat-card`** del dashboard (fase 35): **Total posts**, **Publicados**, **Borradores** — 3 cards, mismos tokens; valores desde `total`, `published`, `drafts`

### Export options (radio cards)

- **D-04:** Opciones de filtro (publicados / todos / borradores) como **cards radio** en contenedor **`.export-options`**
- **D-05:** Cada opción: **`.export-option`** con input radio + título + hint (counts dinámicos Jinja actuales)
- **D-06:** Resaltado selección: JS añade/quita **`.export-option--selected`** (borde primary + fondo sutil) — **no** manipular `style` inline desde JS
- **D-07:** Alternativa CSS-only con `:has(input:checked)` permitida como fallback si JS falla, pero la clase JS es el contrato principal (D-06)

### Form fields and preview

- **D-08:** Sección formulario: **`.profile-section-title`** o equivalente admin para «Opciones de exportación»
- **D-09:** Campos `site_url` y `site_title` sin `style=` inline; hint URL en **`.form-hint`** o clase existente
- **D-10:** Bloque preview fichero: **`.export-preview`** (reemplaza div con background/border inline) — muestra `#filename-preview` + texto formato WXR

### Loading and progress (ROADMAP criterion 2)

- **D-11:** Al submit del form GET: botón submit **disabled**, texto **Generando…**, **`aria-busy="true"`** en botón (o form)
- **D-12:** Reset automático del botón tras **30 segundos** si la descarga no completa (timeout fallback)
- **D-13:** Estado disabled del botón cuando `total == 0` vía clase CSS **`.btn--disabled`** o `disabled` nativo — **no** `style="opacity:.5"` inline

### JavaScript (ROADMAP criterion 4)

- **D-14:** Mover todo JS de export a **`static/js/admin-export.js`**: highlight radio, preview filename, loading state + timeout reset
- **D-15:** Cargar script al final de `export.html` con `<script src="{{ url_for('static', filename='js/admin-export.js') }}" defer></script>`
- **D-16:** Cero bloque `<script>` inline en template (excepto nada — todo externo)

### Instructions and empty state

- **D-17:** Instrucciones importación WordPress: mantener **`<details>` / `<summary>`** nativo «¿Cómo importar en WordPress?» — estilizado vía CSS **`.export-instructions`**, sin emoji ⚠️ en avisos
- **D-18:** Aviso markdown/imágenes dentro de details: texto plano, sin ⚠️ — usar **`.export-instructions__note`** si hace falta énfasis
- **D-19:** Cuando `total == 0`: banner **`.admin-export-warning`** (tokens warning) + botón submit disabled — **no** macro `empty_state` (contexto específico de export, formulario visible pero inactivo)

### Actions and copy

- **D-20:** Botón submit: **Descargar XML para WordPress** — sin emoji ⬇
- **D-21:** Botón secundario: **Cancelar** → `admin.dashboard`
- **D-22:** Eliminar copy «← Posts» del header legacy

### Scope and plans

- **D-23:** Patrón **2 planes** — wave 1 CSS (+ JS file stub si necesario), wave 2 template + JS completo + tests (patrón fases 35–37)
- **D-24:** Tests: `test_admin_export_template.py` — GET `/admin/export`, sin style=/emojis, admin-stats presente, 403 non-admin; opcional assert script src

### Scope exclusions

- **D-25:** No cambios backend, rutas, lógica WXR, `generate_wxr`, filtros query
- **D-26:** No async/streaming export ni barra de progreso real (descarga GET síncrona)

### Claude's Discretion

- Copy exacto subtitle y hints (mantener significado actual)
- Nombres auxiliares: `.export-preview__filename`, `.export-option__hint`
- Si `:has()` puede sustituir parte del JS de highlight, reducir JS manteniendo D-06/D-11
- Número y nombres de tests; patrón `test_admin_dashboard_template.py`
- Orden secciones dentro del card formulario

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project requirements
- `.planning/REQUIREMENTS.md` — UI-07
- `.planning/ROADMAP.md` — Phase 38 success criteria
- `.planning/PROJECT.md` — v2.0 CSS + templates only

### Prior phase context
- `.planning/phases/32-ui-foundation/32-CONTEXT.md` — tokens, badges, form layout
- `.planning/phases/35-admin-dashboard/35-CONTEXT.md` — page_header, admin-stats, admin-stat-card
- `.planning/phases/37-admin-users/37-CONTEXT.md` — page_header pattern, form-check (reference for form patterns)

### Implementation targets
- `templates/admin/export.html` — ~189 lines, ~25 style=, emojis ⬇⚠️, JS inline
- `templates/admin/dashboard.html` — admin-stats reference implementation
- `templates/macros/ui.html` — page_header macro
- `static/css/app.css` — append Admin Export section
- `static/js/admin-export.js` — new file (radio highlight, preview, loading)
- `static/js/app.js` — existing global JS (do not merge unless discretion)
- `views/admin.py` — export(), export_download() (read-only)
- `tests/unit/views/test_admin_dashboard_template.py` — test pattern

### Backend vars (read-only)

| Var | Template | Usage |
|-----|----------|-------|
| `total` | export.html | stat card + radio counts + empty guard |
| `published` | export.html | stat card + radio option |
| `drafts` | export.html | stat card + radio option |

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `page_header` macro (extended with subtitle_class in phase 37)
- `.admin-stats`, `.admin-stat-card`, `.admin-stat-card__label`, `.admin-stat-card__value`
- `.profile-section-title`, `.form-group`, `.btn`, `.card`, `.text-muted`
- `.form-check-list` / `.form-check` from phase 37 (reference only — export uses radio cards)

### Established Patterns
- No emojis since phase 33
- Template-only migrations + external CSS sections in app.css
- GET form to `admin.export_download` with query params `filter`, `site_url`, `site_title`
- Admin back navigation: «Volver al panel» without decorative arrows

### Integration Points
- Dashboard quick action links to `admin.export` (phase 35)
- Download route returns `Response` attachment with `wordpress-export-{timestamp}.xml`
- Flash warning redirect when no posts match filter (backend — unchanged)

</code_context>

<specifics>
## Specific Ideas

- User chose full reuse of dashboard stats pattern (3 cards, not custom grid)
- Radio cards with JS class toggle (not CSS-only :has) as primary contract
- Loading feedback on submit button with 30s timeout reset
- Native details for WordPress import instructions
- Warning banner (not empty_state) when total == 0

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>

---

*Phase: 38-admin-export*
*Context gathered: 2026-05-29*
