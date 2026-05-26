# Phase 27: Dynamic sitemap — Pattern Map

## PATTERN MAPPING COMPLETE

## Analog: utils/url_helpers.py

**Role:** Utilidad SEO con funciones puras + app context.

```python
def absolute_url(path: str) -> str:
    base = normalize_site_url(str(cast(dict[str, Any], current_app.config).get('SITE_URL', '')))
    ...
```

**Apply to sitemap:** Todas las `<loc>` pasan por `absolute_url(url_for(...))` dentro de app context.

## Analog: utils/seo_helpers.py

**Role:** Lógica SEO en utils; views delgadas.

**Apply to sitemap:** `collect_sitemap_urls()` y `render_sitemap_xml()` en `utils/sitemap.py`; view solo responde HTTP.

## Analog: tests/unit/views/test_post_meta.py

**Role:** Test de ruta pública con `test_client`, seed post vía helper `_published_post`.

```python
client = app.test_client()
response = client.get(f'/post/{slug}')
assert response.status_code == 200
```

**Apply to sitemap:** `client.get('/sitemap.xml')` + parse XML con `ElementTree.fromstring`.

## Analog: tests/unit/utils/test_url_helpers.py

**Role:** Tests unitarios de util con `app.app_context()` y `TestingConfig.SITE_URL`.

**Apply to sitemap:** `tests/unit/utils/test_sitemap.py` sin HTTP; assert strings/ElementTree.

## Integration point

| New | Connects to |
|-----|-------------|
| `utils/sitemap.py` | `models.post.Post`, `utils.url_helpers.absolute_url`, `flask.url_for` |
| `views/main.py` route | `utils.sitemap` render + Response |
| `pyrightconfig.json` strict | Añadir `utils/sitemap.py` |
