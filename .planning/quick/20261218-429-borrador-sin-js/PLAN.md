---
type: quick
slug: 429-borrador-sin-js
created: 2026-12-18
origin: incidencia #2 de .planning/v2.2-UAT.md
---

# Quick: el 429 del borrador sin JS habla del límite de IA

## Problema

`POST /admin/post/ai` (formulario sin JavaScript) supera `AI_RATE_LIMIT_PER_HOUR` →
`rate_limited` hace `abort(429)` → página genérica `errors/rate_limit.html`
(«Has enviado demasiados mensajes»), pensada para `/contacto`. Además se pierde lo
escrito en el formulario. Con JS el mensaje ya es el correcto (lo pone el cliente).

## Cambios

- `rate_limited(..., on_limit=...)`: callback opcional que devuelve la respuesta
  cuando se supera el límite; sin él, `abort(429)` como hasta ahora (`/contacto`,
  rutas SSE/JSON).
- `post_ai` pasa un `on_limit` que vuelve a pintar el formulario con lo enviado,
  un flash «Has alcanzado el límite de peticiones de IA por hora. Inténtalo más tarde.»
  (mismo texto que el JS) y estado 429.

## Verificación

Test de integración: con límite 1, el segundo POST sin JS devuelve 429 con el
mensaje de IA, sin «demasiados mensajes» y con el tema conservado. Suite completa
y Pyright sobre los archivos tocados.
