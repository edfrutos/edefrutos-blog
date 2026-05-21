# Phase 19: Entrega frontend — Research

**Researched:** 2026-05-21  
**Domain:** `<picture>` WebP + JPEG fallback en listado y contenido Markdown  
**Confidence:** HIGH (fase 18 entregó `webp_url_for_jpeg`; CONTEXT.md fija D-01–D-14)

## Summary

La fase 19 es **entrega frontend** sobre infraestructura ya lista: companion WebP en disco (f18) y helper URL (f18). El trabajo es (1) macro Jinja reutilizable + `blog.html`, y (2) post-proceso HTML en `rewrite_markdown_image_urls` para imágenes del contenido Markdown.

**Primary recommendation:** Un plan con dos tareas secuenciales — helper markup compartido + macro/listado primero, luego post-proceso Markdown + tests (unit + regresión E2E smoke).

## Phase Requirements

| ID | Requirement | Research support |
|----|-------------|------------------|
| PERF-01c | Templates sirven WebP vía `<picture>` + fallback JPEG | Macro blog + rewrite HTML |
| PERF-01d | Helper companion (f18) consumido en entrega | `webp_url_for_jpeg` en macro y post-proceso |

## Current State

### `templates/blog.html` (L18–20)

- `<img src="{{ post.featured_image_url }}" class="post-featured-image" loading="lazy" width="400" height="300">`
- Sin macro Jinja ni `<picture>`.

### `utils/markdown_helpers.py` `rewrite_markdown_image_urls`

- Regex `_IMG_SRC_RE` captura solo prefijo/src/sufijo del atributo `src`.
- Reemplaza `src` resuelto o elimina tag si no hay fichero.
- **No preserva** estructura completa del tag para envolver en `<picture>` — hay que ampliar regex a tag `<img>` completo.

### `utils/image_helpers.py`

- `webp_url_for_jpeg(relative_path)` listo — requiere `uploads/*.jpg`, check disco, `url_for`.

### `app.py`

- Filter `markdown` → `rewrite_markdown_image_urls`.
- Sin `template_global` para helpers de imagen.

### Tests

- `tests/unit/utils/test_markdown_helpers.py` — 4 tests; sin casos `<picture>`.
- E2E smoke (`test_smoke_home.py`) — no valida imágenes; regresión visual implícita vía CI existente.

## Standard Stack

| Component | Choice | Notes |
|-----------|--------|-------|
| Companion lookup | `webp_url_for_jpeg` | Ya en f18; no duplicar lógica |
| Macro Jinja | `templates/macros/images.html` | Patrón Flask estándar `{% from 'macros/...' import %}` |
| Template global | `@app.template_global()` | Exponer `webp_url_for_jpeg` a macros sin pasar desde views |
| Post-proceso HTML | Ampliar `_IMG_SRC_RE` → tag completo | Preservar `alt`, `class`, `loading`, etc. (D-05) |
| Markup compartido | Función Python `_build_responsive_image_html` | DRY entre macro logic y rewrite (Claude discretion) |
| Tests | `app.app_context()` + ficheros en `static/uploads` | Patrón f18 / test_markdown_helpers |

## Architecture Decisions

### 1. Helper markup compartido

**Choice:** Añadir en `utils/image_helpers.py` (o `markdown_helpers.py` si solo HTML):

```python
def public_url_to_uploads_relative(public_url: str) -> str | None:
    """/static/uploads/foo.jpg → uploads/foo.jpg"""

def build_responsive_image_html(resolved_jpeg_url: str, img_attrs: str) -> str:
    """Emite <picture> si companion WebP; else <img>. img_attrs = resto del tag sin src."""
```

**Why:** Macro Jinja y `rewrite_markdown_image_urls` comparten reglas D-02, D-03, D-13, D-14.  
**Avoid:** Duplicar condicionales externa/webp/externa en Jinja y Python.

### 2. Regex post-proceso

**Choice:** Sustituir `_IMG_SRC_RE` por patrón que capture tag completo:

```python
_IMG_TAG_RE = re.compile(
    r'<img\b([^>]*?\bsrc=")([^"]+)("([^>]*)>)',
    re.IGNORECASE,
)
```

En `_repl`: reconstruir attrs = group(1) prefix + group(3) suffix; llamar `build_responsive_image_html(resolved, attrs)`.

**Why:** D-05 preserva `alt`, `class` de attr_list.  
**Pitfall:** Tags con `src` no primero — regex actual ya asume `src="..."`; mantener misma limitación documentada.

### 3. Macro Jinja

**Choice:** `templates/macros/images.html`:

```jinja
{% macro responsive_image(jpeg_url, alt='', css_class='', loading='lazy', width='', height='') %}
```

- Externa → `<img>` simple (D-08).
- Local → derivar relative path → `webp_url_for_jpeg` vía global → `<picture>` o `<img>` (D-13).

**Register:** `@app.template_global(name='webp_url_for_jpeg')` importando desde `utils.image_helpers`.

### 4. CSS sin cambios

**Choice:** Clase `post-featured-image` en `<img>` fallback (D-09); no mover a `<picture>`.  
**Why:** `.post-featured-image` en `base.html` apunta al elemento visible; flex layout intacto.

### 5. Alcance tests

**Choice:**

| Capa | Qué verificar |
|------|----------------|
| Unit `test_markdown_helpers` | `<picture>` con companion; `<img>` sin; externa sin picture; drop missing |
| Unit macro (opcional) | `app.test_client()` render snippet o `Environment().get_template` |
| Regresión | `pytest tests/unit/` + E2E smoke existente en CI |

**Avoid:** E2E nuevo específico WebP en v1.5 — smoke + unit suficientes salvo gap en roadmap.

## Pitfalls

| Pitfall | Mitigation |
|---------|------------|
| `<picture>` vacío sin source | Solo emitir `<picture>` cuando `webp_url_for_jpeg` ≠ None |
| Path relativo incorrecto | Helper `public_url_to_uploads_relative` centralizado |
| Romper drop missing | Tests regresión `test_rewrite_markdown_image_urls_drops_missing` |
| git-secrets en docs planning | Evitar frase problemática en commits planning (falso positivo hook) |

## Plan Structure Recommendation

**Single plan, 2 tasks, wave 1:**

1. **Task 1:** Helper markup + `template_global` + macro + `blog.html`
2. **Task 2:** Ampliar `rewrite_markdown_image_urls` + pytest + pyright + regresión unit/E2E

**Dependencies:** Task 2 puede reutilizar helper de Task 1 — secuencial en mismo plan.

---
*Phase: 19-entrega-frontend*
