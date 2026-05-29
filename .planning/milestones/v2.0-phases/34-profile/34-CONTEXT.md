# Phase 34: Profile - Context

**Gathered:** 2026-05-28
**Status:** Ready for planning

<domain>
## Phase Boundary

Migrar `auth/profile.html` a CSS compartido en `app.css`: layout sidebar avatar + formulario, upload de avatar con preview, formulario de datos y cambio de contraseña opcional. Sin `style=` inline, sin emojis decorativos, acciones accesibles. Solo templates + CSS; sin cambios backend (`views/auth.py` intacto).

</domain>

<decisions>
## Implementation Decisions

### Page layout

- **D-01:** Mantener layout **sidebar (avatar/info) + formulario** en 2 columnas desktop (`1fr 2fr`), apilado en móvil — clases CSS nuevas, no grid inline
- **D-02:** Header con macro **`page_header`** — título **Mi perfil** (sin emoji 👤), acción secundaria **Volver** en `admin-page-header__actions`
- **D-03:** Reutilizar `.auth-panel__grid` para campos nombre/apellidos en el formulario (2 cols ≥640px, 1 col móvil)

### Avatar upload UX

- **D-04:** Conservar UX completa: **click en avatar** + **zona drag-and-drop** + **preview en tiempo real** + validación 2 MB en JS (comportamiento actual)
- **D-05:** Overlay hover con texto **Cambiar foto** — **sin emoji 📷**
- **D-06:** Mover todo CSS avatar (actualmente `<style>` embebido + inline) a sección **`/* Profile */`** en `app.css`: `.profile-layout`, `.avatar-wrapper`, `.avatar-img`, `.avatar-initial`, `.avatar-overlay`, `.avatar-drop-zone`
- **D-07:** JS avatar (preview, drag-drop, click) permanece **inline en template** — no extraer a `static/js/` en fase 34 (consistente con fase 33 D-02)

### Password section

- **D-08:** Sección cambio de contraseña opcional usa patrón fase 33: **`.password-field` + `.password-toggle`** con **Mostrar/Ocultar** y `aria-controls`/`aria-pressed`
- **D-09:** `autocomplete="new-password"` en ambos campos password; hint opcional vía `small.text-muted` existente

### Actions and confirmations

- **D-10:** CTAs sin emojis: **Guardar cambios**, **Cancelar**, **Eliminar foto** (sin 💾 ni 🗑)
- **D-11:** Eliminar avatar mantiene **`confirm()` del navegador** en `onsubmit` — sin modal custom ni cambios backend
- **D-12:** Enlace Volver sin flecha decorativa ← (texto **Volver** o **Volver al blog** según contexto header vs footer form)
- **D-13:** Username disabled field: estilizar con clase CSS (ej. `.form-control--disabled`) — no `style=` inline

### Scope exclusions

- **D-14:** No cambios en rutas, validación backend, ni lógica `_save_avatar`
- **D-15:** Admin templates (fases 35+) — fuera de scope
- **D-16:** Modal accesible para confirm delete — diferido (confirm() aceptado en fase 34)

### Claude's Discretion

- Nombres exactos de clases CSS profile (`.profile-layout`, `.profile-sidebar`, etc.)
- Si sidebar info usa `.card--compact` o card estándar
- Copy exacto del overlay y drop zone (mantener mensajes actuales salvo quitar emojis)
- Tests: extender `test_auth_templates.py` o nuevo `test_profile_template.py`

</decisions>

<specifics>
## Specific Ideas

- Coherencia visual con auth fase 33 y admin fase 32 — misma tipografía, spacing tokens, focus-visible
- Sidebar muestra avatar, drop zone, badges admin, fechas miembro/último acceso (contenido actual preservado)

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase 32–33 foundation

- `static/css/app.css` — `.admin-page-header*`, `.auth-panel__grid`, `.password-field`, `.password-toggle`
- `templates/macros/ui.html` — macro `page_header`
- `templates/auth/login.html` — referencia toggle password
- `templates/auth/register.html` — referencia grid + auth-panel patterns
- `.planning/phases/32-ui-foundation/32-UI-SPEC.md` — copywriting, spacing, color
- `.planning/phases/33-auth-templates/33-CONTEXT.md` — D-01/D-02 toggles, no emojis
- `.planning/phases/33-auth-templates/33-02-SUMMARY.md` — patrones auth establecidos

### Target and backend (read-only)

- `templates/auth/profile.html` — template actual a migrar
- `views/auth.py` — rutas `profile`, `profile_delete_avatar` (no modificar)
- `DESIGN.md` — tokens, 44px targets, focus-visible

### Requirements

- `.planning/REQUIREMENTS.md` — UI-03 acceptance criteria
- `.planning/ROADMAP.md` — Phase 34 success criteria

### Tests

- `tests/unit/views/test_auth_templates.py` — patrón regresión templates sin inline styles

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets

- `page_header` macro — header con título + acciones
- `.auth-panel__grid` — grid nombre/apellidos
- `.password-field` / `.password-toggle` — toggles contraseña
- `.profile-avatar` en nav — distinto del avatar upload page (no reutilizar directamente)

### Established Patterns

- CSS en `app.css` secciones comentadas; cero `style=` en templates migrados
- JS inline por template para toggles e interacciones ligeras
- Errores server-side vía flash messages (sin cambiar)

### Integration Points

- `GET/POST /auth/profile` — form multipart con avatar
- `POST /auth/profile/delete-avatar` — form separado con CSRF
- `@login_required` — página solo usuarios autenticados

</code_context>

<deferred>
## Deferred Ideas

- Modal accesible para confirmar eliminación de avatar (reemplazar `confirm()`) — backlog o fase a11y audit
- Extraer JS avatar a `static/js/profile.js` — no necesario en fase 34

</deferred>

---

*Phase: 34-profile*
*Context gathered: 2026-05-28*
