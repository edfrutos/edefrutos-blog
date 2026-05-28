# Phase 30: BlogPosting JSON-LD — Patterns

**Mapped:** 2026-05-28

## Closest analogs

| New work | Closest existing | Location |
|----------|------------------|----------|
| JSON-LD helper | `post_meta_description`, `post_social_image_url` | `utils/seo_helpers.py` |
| Template global SEO | `post_social_image_url` registration | `app.py` |
| Head extension block | `{% block meta %}`, `{% block canonical %}` | `templates/base.html`, `post_detail.html` |
| HTML SEO tests | OG/Twitter asserts | `tests/unit/views/test_post_meta.py` |
| Helper unit tests | `test_seo_helpers.py` | `tests/unit/utils/test_seo_helpers.py` |

## Conventions to follow

- Docstrings en español en helpers públicos
- Type hints `dict[str, Any]` para payloads JSON-LD
- URLs absolutas vía `absolute_url()` + `TestingConfig.SITE_URL`
- Sin dependencias nuevas

## Integration points

```
post_detail.html
  └─ block structured_data
       └─ post_blogposting_json_ld(post) | tojson

app.py
  └─ template_global post_blogposting_json_ld

utils/seo_helpers.py
  └─ reuses post_meta_description, post_social_image_url, absolute_url, url_for
```
