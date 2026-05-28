# Phase 32: UI Foundation - Context

**Gathered:** 2026-05-21
**Status:** Ready for planning

<domain>
## Phase Boundary

Extender `static/css/app.css` y `templates/macros/ui.html` con primitivas reutilizables (tokens, clases `.admin-*`/`.auth-*`, macros page_header y empty_state) para que fases 33–39 migren templates sin reinventar estilos. Incluye migración piloto de `login.html` (solo reemplazo `style=` → clases). Sin cambios backend.

</domain>

<decisions>
## Implementation Decisions

### CSS architecture
- **D-01:** Monolito — nuevos estilos admin/auth al final de `app.css` en sección comentada `/* Admin & Auth */`; un solo asset con cache-bust existente
- **D-02:** Naming con prefijo — `.admin-*` y `.auth-*` para componentes específicos; utilidades genéricas existentes (`.flex`, `.gap-2`, `.items-center`) se mantienen
- **D-03:** Tokens formales — extender `:root` con spacing/radius alineados a DESIGN.md (`--space-xs`…`--space-xl`, `--radius-sm`…`--radius-lg` o equivalente)
- **D-04:** Utilidades flex — conservar y usar las utilidades ya presentes en templates admin; no expandir sistema utility-first

### Jinja macros
- **D-05:** Scope mínimo — macros `page_header` y `empty_state` únicamente en fase 32
- **D-06:** Ubicación — `templates/macros/ui.html`
- **D-07:** Import explícito por template — `{% from 'macros/ui.html' import page_header, empty_state %}`
- **D-08:** API `page_header` — parámetros: `title`, `subtitle` opcional, slot/caller para acciones (botones derecha)

### Pilot template
- **D-09:** Piloto `login.html` — validar sistema de clases `.auth-*` en fase 32
- **D-10:** Profundidad piloto — solo reemplazo `style=` inline por clases; markup estructural sin cambios; a11y profunda queda para fase 33

### Iconography
- **D-11:** Texto solo — botones y acciones sin emojis ni iconos SVG; copy directo ("Exportar", "Nuevo post")
- **D-12:** Empty states — criterio implementador: reutilizar `.empty-state__icon` (caja CSS) o heading+copy según contexto

### Density & layout
- **D-13:** Admin compacto — tablas densas, padding 16–20px en superficies admin; alineado registro product
- **D-14:** Card modifiers — `.card--compact`, `.card--flush` (padding:0, overflow para tablas); no nueva clase `.admin-card` separada
- **D-15:** Auth responsive — `.auth-panel` max-width ~420px móvil, ~520px desktop para forms largos (register)

### Claude's Discretion
- Valores exactos de tokens spacing/radius (mapear desde DESIGN.md)
- Orden y agrupación de clases dentro de sección `/* Admin & Auth */`
- Si login piloto adopta macro `page_header` o solo clases CSS (macro disponible para fases siguientes)
- Empty state: icon box vs solo texto por superficie

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Design & product
- `DESIGN.md` — Paleta steel-blue, tokens tipográficos, componentes card/button, registro visual
- `PRODUCT.md` — Registro product (admin/auth) vs brand (público); anti-referencias SaaS; densidad útil admin
- `.impeccable/design.json` — Tokens machine-readable para paridad con DESIGN.md

### Existing implementation
- `static/css/app.css` — Tokens `:root`, `.card`, `.form-group`, `.badge`, `.btn`, `.empty-state`, utilidades flex
- `templates/base.html` — Layout Impeccable, skip link, flash, nav; patrón a no regresionar
- `templates/auth/login.html` — Template piloto; referencia de inline styles a eliminar
- `templates/admin/dashboard.html` — Referencia page header + tabla en card flush

### Milestone scope
- `.planning/REQUIREMENTS.md` — UI-01 acceptance criteria
- `.planning/ROADMAP.md` — Phase 32 success criteria

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `.card`, `.form-group`, `.badge`, `.btn`, `.page-title`, `.empty-state`, `.empty-state__icon` en `app.css`
- Utilidades `.flex`, `.gap-2`, `.items-center`, `.justify-between`, `.mb-2`, `.text-muted`, `.text-center`
- Macro `templates/macros/images.html` — patrón de macros existente
- `base.html` — CSS/JS externos, design tokens ya cargados

### Established Patterns
- Un solo stylesheet `app.css` con `ASSET_VERSION` cache-bust
- Templates extienden `base.html`; bloque `content`
- Admin usa tablas HTML nativas dentro de `.card` con overrides inline (a formalizar con `.card--flush`)
- Auth usa contenedor centrado con max-width inline (a formalizar con `.auth-panel`)

### Integration Points
- Nuevas clases consumidas en fases 33–39 (auth, admin, public)
- Macro `ui.html` importada donde haga falta page header (fase 35+ principalmente)
- Piloto `login.html` demuestra clases `.auth-*` antes de fase 33 completa

</code_context>

<specifics>
## Specific Ideas

- "The Clear Workshop" — sobrio, sin decoración; admin como herramienta densa
- Reemplazar emojis en botones por texto ("Exportar" no "⬇ Exportar")
- Login actual max-width 420px — mantener sensación centrada en auth

</specifics>

<deferred>
## Deferred Ideas

- Macro `form_field` con label/error — scope moderado/rich; fases auth pueden usar clases directas
- Split `admin.css` — descartado; monolito preferido
- SVG icon set — descartado; texto solo en v2.0
- Polish a11y completo en login — fase 33 (UI-02)
- Migración dashboard como piloto — login elegido por menor riesgo

</deferred>

---

*Phase: 32-ui-foundation*
*Context gathered: 2026-05-21*
