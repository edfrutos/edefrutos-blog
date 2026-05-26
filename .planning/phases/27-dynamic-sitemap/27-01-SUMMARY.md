# Phase 27 Summary — Dynamic sitemap

**Completed:** 2026-05-26  
**Requirements:** SEO-04 ✓

## Delivered

| Artifact | Purpose |
|----------|---------|
| `utils/sitemap.py` | `collect_sitemap_urls`, `render_sitemap_xml`, `format_lastmod`, `SitemapEntry` |
| `views/main.py` | Ruta pública `GET /sitemap.xml` (`application/xml`) |
| `tests/unit/utils/test_sitemap.py` | 7 tests (URLs, lastmod, namespace, borradores) |
| `tests/unit/views/test_sitemap_route.py` | 3 tests HTTP |
| `pyrightconfig.json` | `utils/sitemap.py` en strict list |
| `README.md` | `/sitemap.xml` en tabla acceso público |

## Behavior

- URLs: `/blog`, `/contacto`, posts `is_published=True` con `absolute_url()`
- Sin `/`, auth, admin, API ni `?page=`
- `lastmod` posts: `updated_at` (UTC `YYYY-MM-DD`)
- `lastmod` estáticas: `max(updated_at)` publicados; omitido si no hay posts
- XML mínimo: `<loc>` + `<lastmod>` (namespace sitemaps.org)

## Verification

| Check | Result |
|-------|--------|
| `pyright utils/sitemap.py views/main.py` | 0 errors |
| `pytest tests/unit/utils/test_sitemap.py tests/unit/views/test_sitemap_route.py` | 10 passed |
| Regresión `pytest tests/unit/` | 97 passed |

---
*Phase 27 complete*
