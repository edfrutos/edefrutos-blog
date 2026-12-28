---
slug: buscador-etiquetas-rss
date: 2026-12-27
---

# Buscador, páginas por etiqueta y RSS

1. `/buscar?q=`: título, resumen, etiquetas y texto de las entradas publicadas. Sin distinguir tildes ni mayúsculas,
   todas las palabras, por comienzo de palabra («ia» no encuentra «guía»). `noindex`.
2. `/etiqueta/<slug>`: entradas publicadas con esa etiqueta; las etiquetas del blog pasan a ser enlaces. En el sitemap.
3. `/feed.xml`: RSS 2.0 con el texto completo de las 20 últimas, URLs absolutas y autodescubrimiento.
4. Sin migraciones ni variables. Versión 2.9.0.
