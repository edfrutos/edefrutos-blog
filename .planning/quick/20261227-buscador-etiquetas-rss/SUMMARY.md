---
status: complete
date: 2026-12-27
---

# Resumen

- `/buscar?q=` (`utils/post_search.py`): filtra en Python porque `LIKE` en SQLite no ignora tildes. `noindex`.
- `/etiqueta/<slug>`: agrupa variantes («Diseño», «diseno»); 404 si no hay entradas publicadas. Etiquetas enlazadas en
  listados y entradas (no en la vista previa) e incluidas en el sitemap.
- `/feed.xml` (`utils/feed.py`): 20 últimas con texto completo, imagen destacada si el texto no la lleva, y ETag.
- `templates/_post_list.html`: tarjetas y paginación comunes a portada, etiquetas y buscador.
- Versión 2.9.0, `ASSET_VERSION` 10; sin migraciones ni variables nuevas.

## Comprobado
- 702 unitarias e integración, 15 E2E, Pyright sin errores y capturas en escritorio y móvil.
