# Phase 37: Admin Users - Context

**Gathered:** 2026-05-28
**Status:** Ready for planning

<domain>
## Phase Boundary

Migrar `admin/users.html` y `admin/user_edit.html` a layout admin coherente con fases 32–36: tabla responsive con headers semánticos, filtros/tabs accesibles, badges de estado (color + texto), formulario de edición alineado con tokens compartidos. Sin `style=` inline, sin emojis. Solo templates + CSS (+ tests regresión). Sin cambios backend (`views/admin.py` intacto — usar variables existentes `users`, `filter_status`, `pending_count`, `user`).

**Scope:** `users.html` + `user_edit.html` + CSS en `app.css`. `export.html` — fase 38.

</domain>

<decisions>
## Implementation Decisions

### Users list (users.html)

- **D-01:** **`page_header('Usuarios', subtitle)`** — subtitle cuando `pending_count > 0`: texto tipo «N usuario(s) pendiente(s) de aprobación» (sin ⚠️ emoji)
- **D-02:** Acción header: **Volver al panel** → `admin.dashboard` (sin flecha ← decorativa; coherente fase 35)
- **D-03:** Filtros como **botones link** existentes (Todos · Pendientes · Activos · Desactivados) en contenedor **`.admin-users-filters`**
- **D-04:** Badge contador en tab Pendientes cuando `pending_count > 0` — clase CSS **`.admin-users-filters__count`**, no `style=` inline
- **D-05:** Tabla en **`.card.card--flush` > `.admin-table-wrap` > `.admin-table`**; `scope="col"` en `<th>`
- **D-06:** Forms inline fila usan **`.admin-table__inline-form`** y **`.admin-table__actions`** (reutilizar fase 35)
- **D-07:** Acciones fila solo texto: **Editar**, **Aprobar**, **Desactivar**, **Hacer admin** / **Quitar admin**, **Eliminar** — sin ✏️
- **D-08:** Preservar **`confirm()`** en Desactivar y Eliminar (patrón D-15 fase 35)
- **D-09:** Ocultar acciones destructivas/admin para `user.id == current_user.id` — lógica Jinja actual intacta

### Badges and empty state

- **D-10:** **Desactivado** → **`.badge-danger`** o **`.badge-deactivated`** con tokens (eliminar `style="background:#fee2e2…"`)
- **D-11:** Badges estándar: **Pendiente** `badge-warning`, **Activo** `badge-success`, **Admin** `badge-info`, rol no-admin texto muted con clase helper (no inline font-size)
- **D-12:** Sin usuarios en filtro: macro **`empty_state('No hay usuarios con este filtro', body hint)`** — sin emoji 👥

### User edit (user_edit.html)

- **D-13:** Reutilizar **`.profile-layout`** (grid 1fr/2fr, responsive 639px) para sidebar + formulario — patrón fase 34
- **D-14:** Sidebar: avatar inicial circular, badges estado, meta fechas/posts — clases **profile-*** / **admin-user-meta*** donde aplique; **sin emojis** 📅🔑📝
- **D-15:** **`page_header('Editar usuario', subtitle opcional @username)`** + acción **Volver a usuarios** (sin ✏️, sin ←)
- **D-16:** Secciones form: **`.profile-section-title`** para «Datos de la cuenta», «Estado y permisos», «Cambiar contraseña»
- **D-17:** Grid nombre/apellidos: **`.auth-panel__grid`** o equivalente profile grid — sin `style="display:grid…"`
- **D-18:** Checkboxes permisos: clases CSS compartidas (p.ej. **`.form-check`**) — eliminar inline flex/gap/opacity; mantener lógica disabled admin propio + hidden `is_admin`
- **D-19:** Aviso «Estás editando tu propia cuenta»: **`.admin-user-self-warning`** (CSS), texto sin ⚠️ emoji
- **D-20:** Botón submit: **Guardar cambios** sin 💾
- **D-21:** Eliminar bloque **`<style>`** embebido — responsive grids en **`app.css`** sección Admin Users

### Scope and plans

- **D-22:** **2 planes** — wave 1 CSS, wave 2 ambos templates + tests (patrón fases 35–36)
- **D-23:** Tests: `test_admin_users_template.py` — GET `/admin/users`, filtros layout, GET `/admin/users/{id}/edit`, 403 non-admin; sin emojis/style=

### Scope exclusions

- **D-24:** No cambios backend, rutas, CSRF, lógica approve/reject/toggle/delete
- **D-25:** `export.html` — fase 38

### Claude's Discretion

- Copy exacto subtitle pending y empty_state body
- Nombre final badge desactivado: `.badge-danger` vs nueva `.badge-deactivated`
- Password toggles Mostrar/Ocultar en user_edit (no requerido en discuss — opcional si encaja sin scope creep)
- Clases auxiliares `.admin-table__email`, `__date` para celdas muted
- Número y nombres de tests

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project requirements
- `.planning/REQUIREMENTS.md` — UI-06
- `.planning/ROADMAP.md` — Phase 37 success criteria
- `.planning/PROJECT.md` — v2.0 CSS + templates only

### Prior phase context
- `.planning/phases/32-ui-foundation/32-CONTEXT.md` — tokens, admin-table, badges
- `.planning/phases/34-profile/34-CONTEXT.md` — profile-layout, profile-section-title
- `.planning/phases/35-admin-dashboard/35-CONTEXT.md` — page_header, admin-table helpers, confirm delete

### Implementation targets
- `templates/admin/users.html` — ~131 lines, ~15 style=, emojis ⚠️✏️👥
- `templates/admin/user_edit.html` — ~177 lines, many style=, emojis, embedded style block
- `static/css/app.css` — append Admin Users section
- `templates/macros/ui.html` — page_header, empty_state
- `templates/auth/profile.html` — profile-layout reference
- `views/admin.py` — users(), user_edit() (read-only)
- `tests/unit/views/test_admin_dashboard_template.py` — test pattern

### Backend vars (read-only)

| Var | Template | Usage |
|-----|----------|-------|
| `users` | users.html | loop tabla |
| `filter_status` | users.html | active filter tab |
| `pending_count` | users.html | subtitle + badge tab |
| `user` | user_edit.html | edit target |

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `page_header`, `empty_state` macros
- `.admin-table`, `.admin-table-wrap`, `.card--flush`, `.admin-table__inline-form`, `.admin-table__actions`
- `.profile-layout`, `.profile-section-title`, `.profile-meta*`, `.auth-panel__grid`
- `.badge-*` semantic classes from phase 32

### Established Patterns
- No emojis since phase 33
- Template-only migrations
- Row actions with confirm() preserved
- logged_in_client + clean client for 403 tests

### Integration Points
- Dashboard links to `admin.users` when pending_users > 0 (fase 35)
- Filter query param `?filter=pending|active|inactive|all`
- user_edit disables admin checkbox for self + hidden field pattern

</code_context>

<specifics>
## Specific Ideas

- User chose profile-layout reuse for user_edit (not new admin-user-edit grid)
- Filter tabs stay as link buttons with new CSS wrapper
- Both files in one phase, 2-plan wave structure

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>

---

*Phase: 37-admin-users*
*Context gathered: 2026-05-28*
