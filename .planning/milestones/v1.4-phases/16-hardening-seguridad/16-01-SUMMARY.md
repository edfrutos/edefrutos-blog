# 16-01 SUMMARY — url_safe + login redirect seguro

**Completed:** 2026-05-21
**Status:** Done

## Entregables

- `utils/url_safe.py`: `is_safe_redirect_target()` — paths `/...` only, rechaza `//`, `\`, scheme/netloc
- `views/auth.py`: validación en POST; `safe_next` en GET
- `templates/auth/login.html`: hidden field `next` condicional
- `utils/url_safe.py` en `strict[]` de pyrightconfig

## Verificación

- `pyright` → 0 errors
- `pytest tests/ -q` (sin nuevos tests aún) → verde

## Notas

- `urllib.parse.urlparse` en lugar de `werkzeug.urls.url_parse` (Pyright strict sin stubs Werkzeug URLs)
