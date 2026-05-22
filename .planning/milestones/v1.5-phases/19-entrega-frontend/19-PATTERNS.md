# Phase 19: Entrega frontend — Pattern Map

**Mapped:** 2026-05-21  
**Files analyzed:** 6  
**Analogs found:** 5 / 6

## Resumen ejecutivo

La fase 19 conecta `webp_url_for_jpeg` (f18) al frontend vía macro Jinja y post-proceso HTML existente. Analogos: `<img>` en `blog.html`, `rewrite_markdown_image_urls`, `webp_url_for_jpeg`, tests markdown con `app.app_context()`, UI-SPEC listado fase 2.

---

## File Classification

| New/Modified File | Role | Closest Analog | Match Quality |
|-------------------|------|--------------|---------------|
| `templates/macros/images.html` | partial/macro | (none — first macro in project) | new pattern |
| `templates/blog.html` | template | itself L18–20 | exact |
| `utils/markdown_helpers.py` | utility | itself `rewrite_markdown_image_urls` | exact |
| `utils/image_helpers.py` | utility | `webp_url_for_jpeg` | partial |
| `app.py` | factory | `@app.template_filter('markdown')` | partial |
| `tests/unit/utils/test_markdown_helpers.py` | unit-tests | itself + f18 test_image_helpers | partial |

---

## Pattern Assignments

### `templates/macros/images.html` — macro `responsive_image`

**Analog:** Ninguno en repo; convención Flask/Jinja estándar.

**Patrón objetivo:**

```jinja
{% macro responsive_image(jpeg_url, alt='', css_class='post-featured-image', loading='lazy', width='400', height='300') %}
  {# externa → img; local + webp → picture; else img #}
{% endmacro %}
```

**blog.html import:**

```jinja
{% from 'macros/images.html' import responsive_image %}
...
{{ responsive_image(post.featured_image_url, alt=post.title) }}
```

---

### `app.py` — template global

**Analog:** `@app.context_processor` L74 (inyecta vars), `@app.template_filter('markdown')` L86.

**Patrón objetivo:**

```python
from utils.image_helpers import webp_url_for_jpeg

@app.template_global(name='webp_url_for_jpeg')
def _webp_url_for_jpeg(relative_path: str) -> str | None:
    return webp_url_for_jpeg(relative_path)
```

---

### `utils/markdown_helpers.py` — picture en post-proceso

**Analog:** bloque actual L62–76

```62:76:utils/markdown_helpers.py
_IMG_SRC_RE = re.compile(r'(<img\b[^>]*\bsrc=")([^"]+)(")', re.IGNORECASE)

def rewrite_markdown_image_urls(html: str) -> str:
    ...
    def _repl(match: re.Match[str]) -> str:
        resolved = resolve_public_media_url(match.group(2))
        if not resolved:
            return ''
        return f'{match.group(1)}{resolved}{match.group(3)}'
```

**Patrón objetivo:**

```python
from utils.image_helpers import build_responsive_image_html  # o local helper

def _repl(match):
    resolved = resolve_public_media_url(src)
    if not resolved:
        return ''
    attrs = f'{match.group(1)}{match.group(3)}'  # sin src value
    return build_responsive_image_html(resolved, attrs)
```

---

### `utils/image_helpers.py` — helper markup

**Analog:** `webp_url_for_jpeg` L92–100 (existencia + url_for)

**Patrón objetivo:**

```python
def public_url_to_uploads_relative(public_url: str) -> str | None:
    if not public_url.startswith('/static/uploads/') or not public_url.lower().endswith('.jpg'):
        return None
    return public_url[len('/static/'):]

def build_responsive_image_html(resolved_jpeg_url: str, img_attrs: str) -> str:
    if resolved_jpeg_url.startswith(('http://', 'https://', 'data:')):
        return f'<img{img_attrs} src="{resolved_jpeg_url}">'
    rel = public_url_to_uploads_relative(resolved_jpeg_url)
    webp = webp_url_for_jpeg(rel) if rel else None
    if webp:
        return (
            f'<picture>'
            f'<source type="image/webp" srcset="{webp}">'
            f'<img{img_attrs} src="{resolved_jpeg_url}">'
            f'</picture>'
        )
    return f'<img{img_attrs} src="{resolved_jpeg_url}">'
```

(Ajustar formato attrs según regex — asegurar espacio leading en `img_attrs`.)

---

### `tests/unit/utils/test_markdown_helpers.py`

**Analog:** f18 `test_webp_url_returns_url_when_companion_exists` + `test_rewrite_markdown_image_urls_drops_missing`

**Patrón objetivo:**

- Crear `pair.jpg` + `pair.webp` bajo `static/uploads`
- Input: `<p><img src="uploads/pair.jpg" alt="demo" class="center"></p>`
- Assert: output contiene `<picture>`, `<source type="image/webp"`, `pair.webp`, `<img`, `alt="demo"`, `class="center"`
- Sin webp companion: solo `<img src="/static/uploads/old.jpg">`
- Externa: sin `<picture>`

---

## Cross-File Dependencies

```
webp_url_for_jpeg (image_helpers)
    ↓
build_responsive_image_html (image_helpers)
    ↓                          ↓
rewrite_markdown_image_urls   macro responsive_image (blog.html)
    ↓
post_detail via filter markdown
```

---

## Anti-Patterns

| Anti-pattern | Why avoid |
|--------------|-----------|
| Lógica WebP duplicada en Jinja y Python | Divergencia D-02/D-03 |
| `<picture>` sin companion | Markup redundante (D-13) |
| Cambiar CSS flex a `.picture` | Rompe layout 40/60 (D-09) |
| Tocar admin templates | Fuera alcance D-11 |
| Batch re-process históricos | Deferred milestone |

---
*Phase: 19-entrega-frontend*
