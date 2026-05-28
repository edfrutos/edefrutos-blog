# Phase 31: WebSite JSON-LD — Patterns

**Mapped:** 2026-05-28

## Closest analogs

| New work | Closest existing | Location |
|----------|------------------|----------|
| JSON-LD graph helper | `post_blogposting_json_ld()` | `utils/seo_helpers.py` |
| structured_data block | Fase 30 post_detail | `templates/post_detail.html` |
| Listing meta parity | OG/Twitter en blog | `templates/blog.html` |
| Site helpers | `site_meta_*`, `site_listing_og_url` | `utils/seo_helpers.py` |
| HTML JSON-LD test | `test_post_detail_emits_blogposting_json_ld` | `tests/unit/views/test_post_meta.py` |

## Conventions to follow

- `@app.template_global` en `app.py`
- `| tojson` en Jinja para script ld+json
- Tests unit helper + integración HTML con `json.loads`
- Docstrings en español

## Integration points

```
blog.html (posts.page == 1)
  └─ block structured_data
       └─ site_listing_json_ld() | tojson

utils/seo_helpers.py
  └─ site_listing_json_ld() → @graph [WebSite, CollectionPage]
```
