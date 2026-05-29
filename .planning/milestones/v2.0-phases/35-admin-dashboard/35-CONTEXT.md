# Phase 35: Admin Dashboard - Context

**Gathered:** 2026-05-28
**Status:** Ready for planning

<domain>
## Phase Boundary

Migrar `admin/dashboard.html` a layout admin coherente con fase 32: stats cards, acciones rápidas, listado reciente de posts y empty state. Sin `style=` inline, sin emojis. Solo templates + CSS; sin cambios backend (`views/admin.py` intacto — usar variables existentes `posts`, `published`, `pending_users`).

</domain>

<decisions>
## Implementation Decisions

### Stats cards

- **D-01:** Fila de **4 stat cards** debajo del page header: **Total posts**, **Publicados**, **Borradores**, **Usuarios pendientes**
- **D-02:** Valores calculados en Jinja: total=`posts|length`, publicados=`published`, borradores=`posts|length - published`, pendientes=`pending_users`
- **D-03:** Card **Usuarios pendientes** enlaza a `url_for('admin.users')` cuando `pending_users > 0`; si es 0, sin enlace (solo display)

### Page header and quick actions

- **D-04:** Header con macro **`page_header`**: título **Panel de administración**, subtítulo resumen (ej. "X publicados · Y borradores") — reutilizar copy actual
- **D-05:** Sección **`.admin-quick-actions`** debajo de stats con 3 enlaces/botones texto: **Nuevo post**, **Exportar WordPress**, **Gestionar usuarios**
- **D-06:** Quitar emoji ⬇ de Exportar; CTA header puede duplicar acciones principales o solo **Nuevo post** en header actions (quick actions section holds all three — header actions: **Nuevo post** primary + optional duplicate OK)

### Posts table

- **D-07:** Tabla muestra **últimos 10 posts** (`posts[:10]`)
- **D-08:** Si `posts|length > 10`, resto en bloque **`<details><summary>Ver todos (N)</summary>`** con segunda tabla — HTML nativo, sin JS, sin backend
- **D-09:** Tabla usa **`.admin-table`** dentro de **`.card.card--flush`**; forms inline usan clase **`.admin-table__inline-form`** (nuevo CSS) en lugar de `style="display:inline"`

### Empty state

- **D-10:** Sin posts: macro **`empty_state`**: heading **Sin posts todavía**, body **Crea el primer artículo del blog.**, CTA **Crear primer post** → `admin.post_new`
- **D-11:** Sin emoji 📝

### Iconography

- **D-12:** **Solo texto** en botones y acciones rápidas — sin SVG inline, sin emoji (coherente con auth fase 33; UI-04 "CSS/SVG" satisfecho por ausencia de emoji + decoración CSS en stat cards)

### Scope exclusions

- **D-13:** `post_form.html`, `users.html`, `user_edit.html`, `export.html` — fases 36–38
- **D-14:** No cambios backend; no nuevas rutas
- **D-15:** Confirm `confirm()` en delete post — mantener (igual que profile fase 34)

### Claude's Discretion

- Nombres exactos clases CSS: `.admin-stats`, `.admin-stat-card`, `.admin-quick-actions`
- Orden visual stats cards en grid responsive (4 cols desktop → 2 → 1)
- Tag badges en tabla: quitar `style="margin-top: 4px"` → clase `.admin-table__tags`
- Tests: `test_admin_dashboard_template.py` patrón profile fase 34

</decisions>

<specifics>
## Specific Ideas

- Dashboard debe sentirse "product admin" — stats arriba, acciones claras, tabla legible
- Jerarquía: header → stats → quick actions → posts table

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase 32 foundation

- `static/css/app.css` — `.admin-page-header*`, `.admin-table`, `.card--flush`, `.empty-state*`
- `templates/macros/ui.html` — `page_header`, `empty_state`
- `.planning/phases/32-ui-foundation/32-UI-SPEC.md`
- `.planning/phases/32-ui-foundation/32-02-SUMMARY.md`

### Phase 34 reference (admin page pattern)

- `templates/auth/profile.html` — `page_header` usage
- `.planning/phases/34-profile/34-UI-SPEC.md` — copywriting discipline

### Target

- `templates/admin/dashboard.html` — template a migrar
- `views/admin.py` — dashboard route (read-only; vars: posts, published, pending_users)

### Requirements

- `.planning/REQUIREMENTS.md` — UI-04
- `.planning/ROADMAP.md` — Phase 35 success criteria

### Tests

- `tests/unit/views/test_profile_template.py` — logged_in admin client pattern

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets

- `page_header`, `empty_state` macros
- `.admin-table`, `.card--flush` prep from phase 32
- `logged_in_client` / admin auth via `@admin_required`

### Backend context (no changes)

```python
return render_template('admin/dashboard.html',
    posts=posts, published=published, pending_users=pending_users)
```

### Current debt

- ~15 inline `style=` attributes
- Emojis: ⬇ (export), 📝 (empty)
- `pending_users` unused in template

</code_context>

<deferred>
## Deferred Ideas

- SVG icons en acciones rápidas — diferido; fase 35 usa solo texto
- Dashboard widget analytics (views totals, charts) — requiere backend; fuera v2.0 scope

</deferred>

---

*Phase: 35-admin-dashboard*
*Context gathered: 2026-05-28*
