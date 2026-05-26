# Phase 28: Robots & canonical - Context

**Gathered:** 2026-05-26
**Status:** Ready for planning (auto defaults)

<domain>
## Phase Boundary

Servir `/robots.txt` con referencia al sitemap y emitir `<link rel="canonical">` en rutas públicas: `/blog`, `/post/<slug>`, `/contacto`. Sin meta OG en home/listado (fase 29).

</domain>

<decisions>
## Implementation Decisions

### robots.txt
- **D-01:** Ruta `GET /robots.txt`, `Content-Type: text/plain`.
- **D-02:** `User-agent: *`, `Allow: /`, `Disallow: /admin/`, `Disallow: /auth/`.
- **D-03:** Línea `Sitemap:` con URL absoluta de `/sitemap.xml` vía `absolute_url(url_for('main.sitemap'))`.

### Canonical
- **D-04:** Bloque `{% block canonical %}` en `base.html` (después de `<title>`, antes de `{% block meta %}`).
- **D-05:** `/blog` (incl. paginación `?page=N`): canonical siempre `/blog` sin query string.
- **D-06:** `/post/<slug>`: canonical = URL del post.
- **D-07:** `/contacto`: canonical = URL de contacto.
- **D-08:** Todas usan `absolute_url()`; no canonical en admin/auth.

### Implementación
- **D-09:** `utils/robots.py` con `render_robots_txt()` (paridad con `utils/sitemap.py`).

### Tests
- **D-10:** Tests robots.txt (sitemap line, disallow admin) y canonical en blog + post.

</decisions>

<canonical_refs>
## Canonical References

- `.planning/REQUIREMENTS.md` — SEO-05
- `.planning/phases/27-dynamic-sitemap/27-CONTEXT.md` — /blog canónico sin paginación
- `utils/url_helpers.py`, `utils/sitemap.py`, `views/main.py`, `templates/base.html`

</canonical_refs>

<deferred>
## Deferred Ideas

- Meta OG home/listado — Phase 29
- JSON-LD — SEO-07 backlog

</deferred>

---

*Phase: 28-robots-canonical*
*Context gathered: 2026-05-26*
