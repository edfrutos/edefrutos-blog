# Phase 30: BlogPosting JSON-LD — Research

**Researched:** 2026-05-28
**Status:** Complete

## RESEARCH COMPLETE

## Decision: Helper Python + tojson en template

**Chosen:** `post_blogposting_json_ld(post) -> dict` en `utils/seo_helpers.py`, renderizado con `| tojson` en Jinja.

**Rationale:**
- Paridad con meta OG (mismos helpers: `post_meta_description`, `post_social_image_url`, `absolute_url`).
- Tests unitarios del dict sin parsear HTML frágil.
- Escaping seguro vía filtro `tojson` de Jinja2.

**Alternatives considered:**
- Dict inline en Jinja — difícil de testear y duplica lógica meta.
- Microdata en HTML — duplica datos ya presentes en meta tags.

## Decision: Bloque structured_data en base.html

**Chosen:** `{% block structured_data %}{% endblock %}` en `<head>` tras `{% block meta %}`.

**Rationale:** Phase 31 reutilizará el mismo bloque para WebSite en `blog.html`.

## Decision: Campos BlogPosting mínimos (SEO-07)

**Chosen:** headline, description, url, mainEntityOfPage, image, datePublished, dateModified, author (Person), inLanguage.

**Rationale:** Alineado con REQUIREMENTS.md y Google rich results para articles.

**Deferred:** `publisher` Organization — fuera de alcance fase 30.

## Decision: Fechas ISO 8601 UTC

**Chosen:** `YYYY-MM-DDTHH:MM:SSZ` desde `published_at` (fallback `created_at`) y `updated_at`.

**Implementation:** Helper interno `_iso8601_utc(dt)` normalizando timezone-aware a UTC.

## Decision: Tests

**Chosen:** Unit en `test_seo_helpers.py` + integración HTML en `test_post_meta.py` (JSON parseable, campos clave).

## References

- [Schema.org BlogPosting](https://schema.org/BlogPosting)
- `utils/seo_helpers.py`, `templates/post_detail.html`
- `.planning/phases/30-blogposting-json-ld/30-CONTEXT.md`
