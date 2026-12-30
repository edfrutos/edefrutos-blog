---
slug: programar-publicacion
date: 2026-12-30
---

# Programar la publicación de entradas

1. `posts.scheduled_at` (UTC, con índice): migración `m53schedule01`. Una entrada programada sigue siendo un borrador
   (`is_published` falso) y por eso no aparece en el blog, la API, el RSS ni el sitemap hasta su hora.
2. Sin procesos en segundo plano: antes de cada petición se publican las entradas cuya hora ha llegado. Nadie puede ver
   el blog sin hacer una petición, así que equivale a publicar a la hora exacta. La fecha de publicación es la elegida.
3. Editor: fecha y hora con botón «Programar». Una fecha no válida nunca hace perder el texto: se guarda igualmente.
4. Horas en la zona del blog (`SITE_TIMEZONE`, por defecto `Europe/Madrid`), también en las fechas ya visibles, que
   salían en UTC.
5. Versión 2.12.0.

Fuera: enviar a los destinos a la hora programada (el envío exige revisión expresa del administrador).
