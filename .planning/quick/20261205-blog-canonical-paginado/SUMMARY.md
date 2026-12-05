---
type: quick
slug: blog-canonical-paginado
status: complete
completed: 2026-12-05
---

# Resumen: canonical propio en `/blog?page=N`

## Hecho

- Nuevo `blog_canonical_url(page)` en `utils/seo_helpers.py`, registrado como
  template global. Canonical, hreflang y la miga «Página N» salen de la misma
  función, así que no pueden volver a divergir.
- `/blog` y `/blog?page=1` → canonical `/blog`. `/blog?page=N` → `/blog?page=N`.
  `posts.page` ya viene normalizado por `paginate()`.
- Tests: 5 nuevos (3 del helper y la miga, 2 HTTP del canonical en la página
  1) y 2 actualizados (canonical y hreflang en la página 2).
- `PROJECT.md`: la decisión v1.8 queda marcada como revisada y se añade la
  nueva.

## Verificación

- `pytest tests`: 201 passed, 11 deselected (antes 196).
- `pyright app.py utils/seo_helpers.py`: 0 errores.

## Fuera de alcance

- `og:url` del listado sigue apuntando a `/blog` en todas las páginas, lo cual
  es razonable para compartir en redes.
- `sitemap.xml` solo lista `/blog`; Google descubre las páginas paginadas por
  los enlaces de paginación.
