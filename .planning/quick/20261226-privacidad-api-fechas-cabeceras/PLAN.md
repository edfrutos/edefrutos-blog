---
slug: privacidad-api-fechas-cabeceras
date: 2026-12-26
---

# Privacidad de la API, fechas de modificación y cabeceras

1. `/api/posts`: del autor solo el nombre visible. `/api/status`: sin número de usuarios.
2. `/health` público mínimo (estado, BD, versión); el detalle, solo con sesión de administrador. `/health/email`,
   `/metrics` e `/info`, solo administrador. La BD caída no expone el texto del error.
3. `increment_views()` no toca `updated_at` (se veía en sitemap y JSON-LD).
4. Cabeceras de seguridad en todas las respuestas y CORS solo en `/api/*`.
