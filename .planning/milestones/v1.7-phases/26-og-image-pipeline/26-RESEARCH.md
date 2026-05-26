# Phase 26: OG image pipeline — Research

**Researched:** 2026-05-26  
**Domain:** Pillow OG 1200×630, companions `.og.jpg`, integración admin + seo_helpers  
**Confidence:** HIGH (patrones webp/avif fase 17–23; fase 25 meta ya cableada)

## Summary

La fase 26 cierra PERF-02/PERF-02b: generar `.og.jpg` al subir o al guardar post cuando la imagen destacada es un JPEG local, y hacer que `post_social_image_url` prefiera ese companion. La imagen destacada efectiva ya existe vía `Post.featured_image_url` (manual BD o primera imagen Markdown).

**Primary recommendation:** Un plan con dos tareas — (1) módulo `utils/og_image.py` + lookup URL + tests unitarios; (2) hooks en `upload_image` y `post_new`/`post_edit` + actualizar `seo_helpers` + test integración HTML.

## Phase Requirements

| ID | Requirement | Research support |
|----|-------------|------------------|
| PERF-02 | Pipeline genera OG 1200×630 al subir/cambiar featured | upload_image + sync_post_og_image on save |
| PERF-02b | Meta apunta a OG companion o default | post_social_image_url priority chain |

## Current State

### Featured image resolution (`models/post.py`)
- Manual `_manual_featured_image_url` (columna; form admin no la expone).
- Fallback: `extract_first_markdown_image_url(content)` + `resolve_public_media_url`.
- EasyMDE inserta `![alt](/static/uploads/{uuid}.jpg)` tras upload.

### Meta tags (`utils/seo_helpers.py`, fase 25)
- `post_social_image_url` → `absolute_url(featured)` o `default_og_image_url()`.
- **Gap:** no comprueba companion `.og.jpg`.

### Upload (`views/admin.py` L329–406)
- Escribe `{uuid}.jpg`, `.webp`, `.avif` opcional.
- **Gap:** no escribe `.og.jpg`.

### Post save (`post_new`, `post_edit`)
- No post-procesado de imagen tras commit.

### Companion URL pattern (`utils/image_helpers.py`)
- `_companion_url_for_jpeg(relative_path, extension)` — reutilizable con ext `og.jpg` o función dedicada `.og.jpg` suffix.

## Standard Stack

| Component | Choice | Notes |
|-----------|--------|-------|
| Resize | Pillow center crop + LANCZOS | 1200×630 cover |
| Storage | `UPLOAD_FOLDER` / `static/uploads/` | Mismo que JPEG upload |
| URL lookup | `url_for('static', ...)` + existencia disco | Como webp_url_for_jpeg |
| Absolute meta | `absolute_url()` (fase 24) | Ya en seo_helpers |
| Logging | structlog via `current_app.logger.warning` | Patrón webp_write_failed |
| Tests | pytest unit + app.test_client | Patrón test_post_meta.py |

## Architecture Decisions

### 1. Módulo `utils/og_image.py`

```python
OG_IMAGE_SIZE = (1200, 630)

def generate_og_jpeg_bytes(source: bytes) -> bytes: ...
def og_companion_relpath_for_jpeg(jpg_rel: str) -> str | None: ...  # uploads/x.jpg only
def og_url_for_jpeg(relative_path: str) -> str | None: ...
def write_og_companion_from_jpeg_bytes(jpg_bytes: bytes, og_path: str) -> None: ...
def sync_post_og_image(post: Post) -> None: ...
```

### 2. Crop algorithm (cover)

1. `_to_rgb` (reuse from image_helpers or import private — prefer copy minimal or import `_to_rgb` if exported; plan: duplicate small RGB helper or import from image_helpers if made public — **plan uses local _to_rgb copy or import from image_helpers** — actually image_helpers has `_to_rgb` private; og_image can import and use if we add no circular deps — og_image won't import seo; can `from utils.image_helpers import _to_rgb` — private import OK in same project).

2. Compute crop box for target ratio 1200/630 ≈ 1.905.
3. Resize to exactly 1200×630.

### 3. sync_post_og_image logic

```
featured = post.featured_image_url
if not featured or featured.startswith(('http://', 'https://')): return
rel = public_url_to_uploads_relative(featured)  # reuse from image_helpers
if not rel or not rel.endswith('.jpg'): return
read source from static_root/rel
write static_root/{stem}.og.jpg
on OSError: warning
```

### 4. upload_image hook

After writing `jpg_name` bytes to disk:
```python
og_name = f'{file_id}.og.jpg'
try:
    og_bytes = generate_og_jpeg_bytes(variants.jpeg)
    with open(..., og_name, 'wb') as out:
        out.write(og_bytes)
except OSError as e:
    logger.warning('og_write_failed', ...)
```

### 5. seo_helpers update

```python
from utils.og_image import og_url_for_jpeg, public_path_from_featured_url

def post_social_image_url(post):
    featured = post.featured_image_url
    if featured:
        if featured.startswith(('http://', 'https://')):
            return featured
        rel = ... # derive uploads/ rel from /static/uploads/...
        og = og_url_for_jpeg(rel) if rel else None
        if og:
            return absolute_url(og)
        return absolute_url(featured)
    return default_og_image_url()
```

Cleaner: add `og_public_url_for_featured(featured_url: str) -> str | None` in og_image.py.

## Files to Modify

| File | Change |
|------|--------|
| `utils/og_image.py` | **Nuevo** — generate, write, sync, URL lookup |
| `utils/seo_helpers.py` | Prefer OG companion in post_social_image_url |
| `views/admin.py` | OG on upload + sync on post save |
| `tests/unit/utils/test_og_image.py` | **Nuevo** — dimensions, URL, sync |
| `tests/unit/views/test_post_meta.py` | Assert `.og.jpg` in meta when companion exists |
| `tests/unit/views/test_admin_upload.py` | Optional: assert .og.jpg on disk after upload |
| `pyrightconfig.json` | Add utils/og_image.py to strict list |

## Test Strategy

| Test | Assert |
|------|--------|
| `test_generate_og_jpeg_bytes_dimensions` | Pillow open result → size (1200, 630) |
| `test_og_url_returns_none_without_companion` | solo .jpg |
| `test_og_url_returns_path_when_companion_exists` | .jpg + .og.jpg |
| `test_sync_post_og_image_writes_companion` | post con markdown image, file on disk |
| `test_post_detail_meta_uses_og_companion` | HTML contains `.og.jpg` absolute URL |

## Risks

| Risk | Mitigation |
|------|------------|
| Featured markdown URL sin fichero en disco | resolve_public_media_url ya None; sync no-op |
| PNG/GIF featured | sync skip (solo .jpg); meta usa featured URL sin OG |
| Pyright config.get | cast(dict[str, Any], ...) en og_image si usa config |
| Orphan .og.jpg files | Accept (same as webp orphans) |

## Sources

- `.planning/ROADMAP.md` Phase 26 success criteria
- `.planning/REQUIREMENTS.md` PERF-02, PERF-02b
- `utils/image_helpers.py`, `utils/seo_helpers.py`, `views/admin.py`
- `.planning/milestones/v1.7-phases/25-social-meta-tags/25-01-SUMMARY.md`

---
*Phase: 26-og-image-pipeline*
