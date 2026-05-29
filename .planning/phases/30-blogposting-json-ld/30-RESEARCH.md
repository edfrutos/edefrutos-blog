# Phase 30: BlogPosting JSON-LD — Research

**Researched:** 2026-05-27
**Status:** Complete

## RESEARCH COMPLETE

## Decision: Helper Python + `| tojson` en template

**Chosen:** `post_blogposting_json_ld(post: Post) -> dict[str, Any]` en `utils/seo_helpers.py`, renderizado con `| tojson` en Jinja.

**Rationale:**
- Alineado con CONTEXT D-05/D-08: misma capa que `post_meta_description` y `post_social_image_url`.
- Tests unitarios del dict sin parsear HTML frágil.
- Escaping seguro vía filtro `tojson` de Jinja2.

**Alternatives considered:**
- Dict inline en Jinja — difícil de testear, duplica lógica meta.
- Microdata en HTML — duplica datos ya presentes en meta tags.

## Decision: Bloque `structured_data` en base.html

**Chosen:** `{% block structured_data %}{% endblock %}` en `<head>` tras `{% block meta %}`.

**Rationale:** Phase 31 reutiliza el mismo bloque para WebSite en `blog.html` (patrón ya establecido en codebase).

## Decision: Campos BlogPosting — mínimo SEO-07 (CONTEXT D-03/D-04)

**Chosen (obligatorios):** `@context`, `@type`, `headline`, `description`, `url`, `image`, `datePublished`, `dateModified`, `author` (Person con `name`).

**Excluidos por CONTEXT:** `publisher`, `keywords`, `mainEntityOfPage`, `articleBody`, `inLanguage`.

**Nota:** Si el código existente incluye campos opcionales extra (p. ej. `mainEntityOfPage`, `inLanguage`), no bloquean cumplimiento SEO-07; no añadir nuevos campos fuera de scope en esta fase.

## Decision: Autor Person mínimo

**Chosen:** `author: { "@type": "Person", "name": full_name }` con fallback `'Autor'`.

**Deferred:** `url`, `email`, `alternateName` — no hay perfil público de autor.

## Decision: Fechas ISO 8601 UTC

**Chosen:** `YYYY-MM-DDTHH:MM:SSZ` desde `published_at` (fallback `created_at` si None) y `updated_at`.

**Implementation:** Helper interno `_iso8601_utc(dt)` normalizando timezone-aware a UTC.

## Decision: Tests

**Chosen:**
- Unit: `tests/unit/utils/test_seo_helpers.py` — assert dict campos SEO-07.
- Integración: `tests/unit/views/test_post_meta.py` — GET post publicado, parse JSON del `<script>`, assert `@type`, headline, url, image absoluta, author, fechas.

## References

- [Schema.org BlogPosting](https://schema.org/BlogPosting)
- [Google — Article structured data](https://developers.google.com/search/docs/appearance/structured-data/article)
- `utils/seo_helpers.py`, `templates/post_detail.html`, `app.py`
- `.planning/phases/30-blogposting-json-ld/30-CONTEXT.md`
