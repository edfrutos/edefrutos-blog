---
type: quick
slug: blog-canonical-paginado
created: 2026-12-05
origin: /code-review 7c02351...HEAD (eje Spec, SEO-09)
---

# Quick: canonical propio en `/blog?page=N`

## Problema

En `/blog?page=N` la miga de pan apunta a `/blog?page=N`, pero el canonical y
los hreflang apuntan a `/blog`. La revisión lo marcó como incumplimiento del
criterio 2 de la fase 42 («mismo criterio que canonical»). Según la guía de
paginación de Google, lo incorrecto es el canonical: «avoid using the first page
as the canonical page».

## Decisión (usuario, 2026-12-05)

Canonical propio en cada página paginada. Revisa la decisión v1.8 «Canonical
/blog sin paginación».

## Cambios

1. `utils/seo_helpers.py`: `blog_canonical_url(page)` devuelve `/blog` en la
   página 1 y `/blog?page=N` en las demás. `blog_breadcrumb_json_ld()` lo reutiliza.
2. `app.py`: registrar `blog_canonical_url` como template global.
3. `templates/blog.html`: canonical y hreflang con `blog_canonical_url(posts.page)`.
4. Tests: helper, canonical en p1, `?page=1` y p2, hreflang en p2, y que la
   última miga coincida con el canonical.
5. `.planning/PROJECT.md` (Key Decisions) y `STATE.md`.

## Verificación

- `pytest tests` sin regresiones; `pyright` 0 errores en `app.py` y `utils/seo_helpers.py`.
