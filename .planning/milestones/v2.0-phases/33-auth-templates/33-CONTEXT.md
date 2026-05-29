# Phase 33: Auth Templates - Context

**Gathered:** 2026-05-21
**Status:** Ready for planning

<domain>

## Phase Boundary

Migrar `register`, `forgot_password`, `reset_password` y `pending` a clases `.auth-panel*` de fase 32; re-touch a11y en `login.html`. Sin emojis, sin `style=` inline, WCAG 2.2 AA en formularios auth. Sin cambios backend. `profile.html` queda en fase 34.

</domain>
<decisions>

## Implementation Decisions

### Password visibility toggle

- **D-01:** Unificar register y reset_password con patrón login: `.password-field` + `.password-toggle` con texto **Mostrar** / **Ocultar** (no emoji 👁)
- **D-02:** Mantener `aria-controls`, `aria-pressed` en cada toggle; JS inline por template (no extraer a `static/js/auth.js` en fase 33)
- **D-03:** Register/reset con dos campos password usan IDs únicos; función toggle reutilizable por par `(inputId, btnId)` como hoy pero con clases CSS fase 32

### Register layout

- **D-04:** Contenedor `.auth-panel` (520px desktop vía breakpoint fase 32, 420px móvil)
- **D-05:** Grid nombre/apellidos con clase `.auth-panel__grid` — 2 columnas ≥640px, 1 columna en móvil
- **D-06:** Submit y footer links usan `.auth-panel__submit` y `.auth-panel__link` como login

### Pending page

- **D-07:** Estructura `.auth-panel` > `.card` — sin emoji ⏳
- **D-08:** Opcional: `.empty-state__icon` caja CSS (guión), no macro `empty_state` completa — página es estado post-registro, no listado vacío
- **D-09:** CTA primario: enlace/botón **Volver al blog** (texto solo, sin flecha decorativa ← si se puede evitar)

### Accessibility (WCAG full en fase 33)

- **D-10:** Todas las pantallas auth en scope: login, register, forgot, reset, pending
- **D-11:** `autocomplete` apropiado: `username`, `email`, `current-password`, `new-password` según campo
- **D-12:** Hints en label (ej. mín. 8 caracteres) vinculados con `aria-describedby` donde el hint no esté solo en label visible
- **D-13:** Campos required con `required` + label visible; errores server-side siguen vía flash (sin cambiar backend)
- **D-14:** Login re-touch: añadir autocomplete + aria coherente con resto (fase 32 solo migró estilos)

### Scope exclusions

- **D-15:** `profile.html` — fase 34 (UI-03)
- **D-16:** Emails — fuera de scope v2.0
- **D-17:** No nuevas rutas ni validación backend

### Claude's Discretion

- Copy exacto de CTAs (mantener "Solicitar acceso", "Enviar enlace", etc. salvo genéricos prohibidos UI-SPEC)
- Si `.auth-panel__grid` va en fase 33 CSS o se añade bloque pequeño a `app.css` Admin & Auth
- Pending: usar o no `.empty-state__icon` (preferir caja CSS sobria si aporta jerarquía)

</decisions>

<canonical_refs>

## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase 32 foundation

- `static/css/app.css` — `.auth-panel*`, `.password-field`, `.password-toggle` (§ Admin & Auth)
- `templates/auth/login.html` — referencia piloto estilos + toggle
- `templates/macros/ui.html` — `empty_state` disponible pero no obligatorio en pending
- `.planning/phases/32-ui-foundation/32-UI-SPEC.md` — copywriting, color, spacing
- `.planning/phases/32-ui-foundation/32-02-SUMMARY.md` — patrones establecidos

### Product & requirements

- `PRODUCT.md` — registro product, anti-referencias SaaS
- `DESIGN.md` — tokens, focus-visible, 44px targets
- `.planning/REQUIREMENTS.md` — UI-02 acceptance criteria
- `.planning/ROADMAP.md` — Phase 33 success criteria

### Tests

- `tests/unit/views/test_login_template.py` — extender patrón a otras auth templates
- `tests/e2e/test_login_admin.py` — E2E login debe seguir verde
- `tests/integration/test_auth_csrf.py` — register/login CSRF

</canonical_refs>

<code_context>

## Existing Code Insights

### Already migrated (fase 32)

- `login.html` — `.auth-panel*`, sin `style=`, toggle texto Mostrar/Ocultar

### Pending migration

| Template | Inline styles | Emojis |
|----------|---------------|--------|
| `register.html` | ~15 | 👁 ×2 |
| `reset_password.html` | ~12 | 👁 ×2 |
| `forgot_password.html` | ~8 | — |
| `pending.html` | ~5 | ⏳ |

### Reusable CSS (existente)

- `.auth-panel`, `.auth-panel__title`, `.auth-panel__lead`, `.auth-panel__link`, `.auth-panel__submit`, `.auth-panel__row`
- `.password-field`, `.password-toggle` (lines ~453–479 app.css)
- `.form-group`, `.btn`, `.card`

### New CSS likely needed

- `.auth-panel__grid` — `display: grid; grid-template-columns: 1fr 1fr; gap: var(--space-md);` + `@media (max-width: 639px) { grid-template-columns: 1fr; }`

### Integration points

- Forms POST unchanged; CSRF tokens preserved
- Flash messages en `base.html` — no modificar

</code_context>

<specifics>
## Specific Ideas

- Coherencia visual: las 5 pantallas auth deben sentirse como el login ya pulido
- Register más ancho en desktop por grid de nombre/apellidos — usar auth-panel 520px nativo
- Pending: tono informativo calmado, sin dramatismo visual (no emoji reloj)

</specifics>

<deferred>
## Deferred Ideas

- Extraer JS auth a `static/js/auth.js` — nice-to-have post fase 33
- `profile.html` — fase 34
- Macro `form_field` — no necesaria si form-group + labels bastan
- BreadcrumbList / SEO auth — N/A (no indexables)

</deferred>

---

*Phase: 33-auth-templates*
*Context gathered: 2026-05-21*
