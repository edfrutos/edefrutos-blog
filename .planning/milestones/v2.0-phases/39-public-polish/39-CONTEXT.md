# Phase 39: Public Polish - Context

**Gathered:** 2026-05-29
**Status:** Ready for planning

<domain>
## Phase Boundary

Pulir superficies públicas del blog con registro **brand** (ritmo editorial, sobrio): `contact.html`, `blog.html`, `post_detail.html`, `index.html`, `error.html`, `errors/rate_limit.html`. Eliminar `style=` inline y emojis decorativos; alinear tipografía y tokens a DESIGN.md. **Sin cambios backend** ni bloques SEO (`{% block meta %}`, `{% block structured_data %}`, `{% block canonical %}`, macro `responsive_image` / `<picture>` intactos).

**Fuera de scope:** admin, auth, email templates, cambios en views/models/rutas.

</domain>

<decisions>
## Implementation Decisions

### Blog listing (`blog.html`)

- **D-01:** Mantener layout card **imagen 40% + texto 60%** (`.post-card-content` existente); apilado en móvil vía CSS responsive ya presente
- **D-02:** **Eliminar todas las flechas decorativas** — CTAs «Leer →» → «Leer»; paginación «← Anterior» / «Siguiente →» → texto sin flechas (coherente fases 35–38 admin)
- **D-03:** Metadatos con **autor prominente** (nombre visible); fecha y vistas en `.text-muted` secundarios; tags/badges conservados
- **D-04:** Empty state vía macro **`empty_state`** — título «Aún no hay artículos», copy condicional admin/visitante, CTA admin si aplica
- **D-05:** Cero `style=` inline en cards, metadatos y paginación — mover a clases existentes (`.text-muted`, `.mb-2`, utilidades) o nuevas mínimas en sección Public

### Error pages (`error.html`, `errors/rate_limit.html`)

- **D-06:** Sustituir emojis (🔍🔒⚠️❌) por **`.empty-state__icon`** con **código numérico** (404, 403, 500) — sin iconos SVG ni emojis (fase 32 D-11)
- **D-07:** Layout **card centrada estrecha** (~500px max-width) con clases CSS — equivalente visual al actual pero sin inline styles
- **D-08:** Acciones de recuperación: **solo CTA primario «Ir al blog»** — eliminar botón `history.back()` y enlace «Página anterior»
- **D-09:** `rate_limit.html`: **card tono warning** con tokens `--warning-*` / `.text-warning` — mensaje centrado, sin código HTTP; distinto de error genérico pero misma familia visual (card centrada)

### Contact (`contact.html`)

- **D-10:** Encabezado con macro **`page_header('Contacto', subtitle)`** **fuera** de la card — subtitle conserva intención del párrafo intro actual
- **D-11:** Formulario **estrecho ~560px centrado** (sensación íntima, distinta del ancho lectura 900px) — card o wrapper con max-width vía CSS
- **D-12:** Hints auxiliares (ej. «Mínimo 10 caracteres») vía **`.form-hint`** existente en `app.css`
- **D-13:** Campo honeypot anti-spam: clase **`.visually-hidden`** (añadir a CSS si no existe) — reemplaza `style="display:none"` inline; mantener `aria-hidden="true"`

### Post detail (`post_detail.html`)

- **D-14:** **Polish completo** — eliminar flecha «← Volver al blog»; revisar espaciado footer de acciones admin (Editar / Publicar)
- **D-15:** Form toggle publicar: reemplazar `style="display:inline"` por **clase utility** (ej. `.form-inline` o flex en contenedor padre)
- **D-16:** No modificar bloques SEO ni `.post-content` / `.article-header` salvo inline styles residuales

### Home (`index.html`)

- **D-17:** **Mejorar `.home-hero`** con más ritmo editorial — tipografía/spacing brand; **sin cambiar copy** del h1, subtítulo ni CTA
- **D-18:** CTA «Ver todos los artículos» mantiene texto; pulir presentación visual únicamente

### CSS architecture

- **D-19:** **Extender clases existentes** (`.post-card-*`, `.article-*`, `.home-hero`, `.pagination`, `.empty-state`) — prefijo **`.public-*` solo donde no exista patrón** (error page, contact wrapper, visually-hidden)
- **D-20:** Nueva sección **`/* Public */`** al **final de `app.css`**, tras `/* Admin & Auth */`
- **D-21:** Añadir **`.visually-hidden`** (sr-only pattern) en sección Public o utilidades globales
- **D-22:** Monolito `app.css` — sin split de stylesheet (fase 32 D-01)

### SEO preservation (locked — ROADMAP criterion 2)

- **D-23:** **No editar** bloques `{% block meta %}`, `{% block structured_data %}`, `{% block canonical %}` en blog/post_detail/contact
- **D-24:** **No alterar** markup de `responsive_image` / `<picture>` ni clases que afecten featured images

### Claude's Discretion

- Valores exactos max-width (error ~500px, contact ~560px)
- Detalle tipográfico del hero enhancement (spacing, display size dentro tokens DESIGN.md)
- Layout exacto metadatos «autor prominente» (orden líneas, separadores ·)
- Nombres finales de clases utility mínimas (`.form-inline`, `.contact-form-wrap`, `.error-page`)
- Si `page_header` en contact necesita slot de acciones vacío o omitir actions

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Design & product
- `DESIGN.md` — Tokens brand, tipografía display/headline/body, registro editorial, anti-patterns (sin gradientes SaaS, sin emojis)
- `PRODUCT.md` — Registro **brand** para superficies públicas vs **product** admin/auth; «Dos registros, una voz»
- `.impeccable/design.json` — Tokens machine-readable

### Requirements & roadmap
- `.planning/REQUIREMENTS.md` — UI-08 acceptance criteria
- `.planning/ROADMAP.md` — Phase 39 success criteria (inline styles, SEO intacto, featured images, tipografía brand)

### Prior phase patterns
- `.planning/phases/32-ui-foundation/32-CONTEXT.md` — Monolito app.css, sin emojis, macros `page_header`/`empty_state`, utilidades flex
- `.planning/phases/38-admin-export/38-CONTEXT.md` — `.form-hint`, eliminación flechas decorativas en CTAs admin

### Implementation targets
- `static/css/app.css` — Tokens `:root`, `.post-card-*`, `.article-*`, `.home-hero`, `.form-hint`, `.empty-state`
- `templates/macros/ui.html` — `page_header`, `empty_state`
- `templates/macros/images.html` — `responsive_image` (no regresionar)
- `templates/blog.html` — ~8 inline styles + empty state actual
- `templates/contact.html` — inline styles en header y honeypot
- `templates/error.html` — emojis + inline styles
- `templates/errors/rate_limit.html` — mínimo, sin patrón
- `templates/post_detail.html` — 1 inline style admin toggle; flecha en footer
- `templates/index.html` — `.home-hero` limpio, candidato a enhancement editorial

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `.post-card-content`, `.post-featured-image`, `.post-card-text`, `.post-card-placeholder` — layout blog listing ya definido
- `.article-header`, `.article-lead`, `.article-meta`, `.post-content` — post detail mayormente pulido
- `.home-hero` — index hero base
- `.pagination` — paginación con flechas a eliminar en template
- `.empty-state`, `.empty-state__icon` — error pages y blog empty (macro)
- `.form-hint` — hints contacto (línea ~1652 app.css)
- Macro `page_header`, `empty_state` en `templates/macros/ui.html`
- Macro `responsive_image` — entrega AVIF/WebP/JPEG; no tocar

### Established Patterns
- Templates extienden `base.html`; bloques SEO en sub-bloques separados
- Utilidades `.flex`, `.gap-2`, `.text-muted`, `.mb-2` usadas en blog con inline redundante
- Admin/auth usan prefijos `.admin-*`/`.auth-*`; público mezcla clases semánticas sin prefijo
- Sin `.visually-hidden` ni `.sr-only` en CSS actual — hay que añadir

### Integration Points
- Import `{% from 'macros/ui.html' import page_header, empty_state %}` en blog/contact
- CSS nuevo en sección `/* Public */` al final de `app.css`
- Tests E2E contacto (`tests/e2e/`) — verificar formulario sigue funcionando tras cambio honeypot class

</code_context>

<specifics>
## Specific Ideas

- Registro brand: ritmo editorial en listado y hero, no densidad admin
- «The Clear Workshop» — sobrio, sin decoración; errores informativos sin dramatismo emoji
- Coherencia con admin reciente: CTAs sin flechas, copy directo

</specifics>

<deferred>
## Deferred Ideas

- Modal custom o ilustraciones en error pages — empty-state icon box suficiente
- Rediseño layout blog (timeline, grid) — layout split actual confirmado
- Dark mode — UI-10 backlog
- Email templates polish — UI-09 fuera scope v2.0
- hreflang / BreadcrumbList JSON-LD — SEO-08/09 backlog

</deferred>

---

*Phase: 39-public-polish*
*Context gathered: 2026-05-29*
