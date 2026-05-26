# Phase 24: Site URL foundation — Context

**Gathered:** 2026-05-26
**Status:** Ready for planning (auto defaults)

<domain>
## Phase Boundary

Configurar `SITE_URL` y helper `absolute_url` reutilizable en templates y Python para fases 25–26 (meta OG/Twitter). Sin meta tags aún, sin pipeline OG image.

</domain>

<decisions>
## Implementation Decisions

### Config SITE_URL
- **D-01:** `Config.SITE_URL` desde `os.environ.get('SITE_URL', 'http://localhost:5003')`, normalizado sin barra final.
- **D-02:** `TestingConfig.SITE_URL = 'https://test.example.com'` para tests deterministas.

### Helper absolute_url
- **D-03:** Módulo `utils/url_helpers.py` con `normalize_site_url()` (puro) y `absolute_url(path)` (requiere app context).
- **D-04:** Si `path` ya es `http://` o `https://`, devolver sin modificar.
- **D-05:** Paths relativos sin `/` inicial reciben `/` antes de concatenar; base sin barra final evita doble slash.
- **D-06:** Path vacío → devuelve solo `SITE_URL` (raíz del sitio).

### Exposición en templates
- **D-07:** `@app.template_global(name='absolute_url')` en `app.py` (mismo patrón que `webp_url_for_jpeg`).

### Documentación
- **D-08:** `.env.example`, README (sección config) y DEPLOY.md (bloque producción) documentan `SITE_URL`.

### Tests
- **D-09:** `tests/unit/utils/test_url_helpers.py` — normalización base URL, join path, absolutos passthrough, fallback dev.

</decisions>

<deferred>
## Deferred to Phase 25+

- Meta tags Open Graph / Twitter en `post_detail.html`
- Imagen OG por defecto y pipeline 1200×630
- Reutilizar `SITE_URL` en export WXR admin (sigue usando input manual del formulario)

</deferred>
