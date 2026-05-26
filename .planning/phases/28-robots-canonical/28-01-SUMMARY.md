# Phase 28 Summary — Robots & canonical

**Completed:** 2026-05-26  
**Requirements:** SEO-05 ✓

## Delivered

| Artifact | Purpose |
|----------|---------|
| `utils/robots.py` | `render_robots_txt()` con Allow/Disallow + Sitemap |
| `views/main.py` | `GET /robots.txt` (`text/plain`) |
| `templates/base.html` | Bloque `{% block canonical %}` |
| `templates/blog.html` | Canonical `/blog` (sin `?page=`) |
| `templates/contact.html` | Canonical `/contacto` |
| `templates/post_detail.html` | `<link rel="canonical">` en bloque dedicado |
| Tests | 6 nuevos (2 utils + 4 HTTP/canonical) |
| `README.md` | `/robots.txt` en tabla pública |

## Behavior

- **robots.txt:** `Allow: /`, `Disallow: /admin/`, `Disallow: /auth/`, `Sitemap: {absolute}/sitemap.xml`
- **Canonical:** blog (paginación incl.), contacto, post detail — URLs absolutas vía `absolute_url()`

## Verification

| Check | Result |
|-------|--------|
| `pyright utils/robots.py views/main.py` | 0 errors |
| Phase 28 tests | 6 passed |
| Regresión unitaria | 103 passed |

---
*Phase 28 complete*
