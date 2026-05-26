# Phase 27: Dynamic sitemap — Research

**Researched:** 2026-05-26
**Status:** Complete

## RESEARCH COMPLETE

## Decision: Generación XML con stdlib

**Chosen:** `xml.etree.ElementTree` en `utils/sitemap.py`

**Rationale:**
- Escapa `<loc>` automáticamente (URLs con caracteres especiales).
- Sin dependencias nuevas; coherente con stack Flask minimal.
- Type hints + funciones puras testables sin HTTP.

**Alternatives considered:**
- Template Jinja `sitemap.xml` — más difícil garantizar escaping y namespace.
- String builder manual — propenso a errores de escape.

## Decision: Ruta en main_bp

**Chosen:** `@main_bp.route('/sitemap.xml')` en `views/main.py` delegando a `render_sitemap_xml(collect_sitemap_urls())`.

**Rationale:** Misma blueprint que `/blog`, `/contacto`, `/post/<slug>`; URLs vía `url_for('main.*')`.

## Decision: Formato lastmod

**Chosen:** `YYYY-MM-DD` en UTC (W3C date subset aceptado por sitemaps.org y Google).

**Implementation:** `updated_at.astimezone(timezone.utc).strftime('%Y-%m-%d')` para posts; estáticas usan `max(updated_at)` de posts publicados o omiten tag si no hay posts.

## Decision: Consultas SQLAlchemy

**Posts:** `Post.query.filter_by(is_published=True).order_by(Post.published_at.desc())`

**Max lastmod estáticas:** `db.session.query(func.max(Post.updated_at)).filter(Post.is_published.is_(True)).scalar()`

## Decision: Content-Type

**Chosen:** `Response(render_sitemap_xml(...), mimetype='application/xml')`

## Integration checklist

| Requirement | Approach |
|-------------|----------|
| SEO-04 sitemap dinámico | `/sitemap.xml` + query posts publicados |
| URLs absolutas | `absolute_url(url_for(...))` |
| /blog, /contacto, posts | `collect_sitemap_urls()` orden fijo |
| Sin paginación | No generar query `page=` |
| lastmod posts | `updated_at` |
| lastmod estáticas | max updated_at o omitir |
| Tests | unit `test_sitemap.py` + route test con `test_client` |

## References

- [Sitemaps.org protocol](https://www.sitemaps.org/protocol.html)
- `utils/url_helpers.py` — `absolute_url()`
- `.planning/phases/27-dynamic-sitemap/27-CONTEXT.md` — D-01 a D-11
