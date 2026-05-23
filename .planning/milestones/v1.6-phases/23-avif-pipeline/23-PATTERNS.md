# Phase 23 Patterns

**Phase:** 23 — AVIF pipeline
**Mapped:** 2026-05-22

## Pattern Assignments

| File | Role | Analog | Notes |
|------|------|--------|-------|
| `utils/image_helpers.py` | AVIF encode + helpers | fase 17 WebP | `_encode_under_budget` AVIF |
| `views/admin.py` | Persist `.avif` | webp write block L388-392 | try/except OSError |
| `templates/macros/images.html` | `<source avif>` | webp source L8-10 | AVIF first |
| `app.py` | template_global | `webp_url_for_jpeg` L88-90 | `avif_url_for_jpeg` |
| `tests/unit/utils/test_image_helpers.py` | Unit encode/url | `_assert_webp` pattern | `_assert_avif` |
| `tests/unit/views/test_admin_upload.py` | Upload triple | jpg+webp assert | +avif conditional |
| `tests/unit/utils/test_markdown_helpers.py` | picture markup | `emits_picture` | avif source |
| `tests/unit/templates/test_responsive_image_macro.py` | macro | webp companion | avif+webp |

## Reference: WebP companion URL (image_helpers.py)

```python
def webp_url_for_jpeg(relative_path: str) -> str | None:
    if not relative_path.startswith('uploads/') or not relative_path.lower().endswith('.jpg'):
        return None
    webp_rel = f'{relative_path[:-4]}.webp'
    ...
```

## Target: avif_url_for_jpeg

```python
def avif_url_for_jpeg(relative_path: str) -> str | None:
    ...
    avif_rel = f'{relative_path[:-4]}.avif'
```

## Target: build_responsive_image_html

```python
avif = avif_url_for_jpeg(rel) if rel else None
webp = webp_url_for_jpeg(rel) if rel else None
if avif or webp:
    parts = ['<picture>']
    if avif:
        parts.append(f'<source type="image/avif" srcset="{avif}">')
    if webp:
        parts.append(f'<source type="image/webp" srcset="{webp}">')
    parts.append(f'<img{img_attrs} src="{resolved_jpeg_url}">')
    parts.append('</picture>')
    return ''.join(parts)
```

## Target: admin upload write

```python
if variants.avif is not None:
    try:
        with open(os.path.join(upload_folder, f'{file_id}.avif'), 'wb') as out:
            out.write(variants.avif)
    except OSError as e:
        logger.warning('avif_write_failed', error=str(e))
```

## Target: macro responsive_image

```jinja
{% set avif = avif_url_for_jpeg(rel) if ... else none %}
{% set webp = webp_url_for_jpeg(rel) if ... else none %}
{% if avif or webp %}
<picture>
  {% if avif %}<source type="image/avif" srcset="{{ avif }}">{% endif %}
  {% if webp %}<source type="image/webp" srcset="{{ webp }}">{% endif %}
  <img ...>
</picture>
```

## AVIF availability guard

```python
from PIL import features

def _avif_codec_available() -> bool:
    return bool(features.check('avif'))
```

---
*Pattern mapping complete*
