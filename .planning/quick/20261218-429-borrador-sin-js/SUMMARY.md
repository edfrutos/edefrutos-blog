---
type: quick
slug: 429-borrador-sin-js
status: complete
completed: 2026-12-18
---

# Resumen

- `rate_limited()` acepta `on_limit`: construye la respuesta al superar el límite; sin él sigue el `abort(429)` genérico (`/contacto`, rutas SSE/JSON de IA, cuyo mensaje pone el JS).
- `POST /admin/post/ai` (sin JS) usa `_post_ai_rate_limited()`: vuelve a pintar el formulario con lo escrito, flash `AI_RATE_LIMIT_MESSAGE` (mismo texto que el JS) y estado 429.
- Test nuevo `test_rate_limit_without_js_keeps_form_and_explains_ai_limit` (fallaba antes del cambio). 556 passed; Pyright 0 errores en `utils/rate_limit.py` y `views/admin.py`.
