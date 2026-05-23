# Phase 23 Research: AVIF Pipeline

**Researched:** 2026-05-22
**Phase:** 23 — AVIF pipeline
**Requirements:** PERF-03, PERF-03b

## Current State

| Component | Estado |
|-----------|--------|
| `OptimizedImageVariants` | `jpeg` + `webp` únicamente |
| Upload admin | Persiste `{uuid}.jpg` + `{uuid}.webp` |
| Entrega | `<picture>` con `<source type="image/webp">` + `<img>` JPEG |
| Helpers | `webp_url_for_jpeg`, `build_responsive_image_html` |
| AVIF | **No implementado** |
| Pillow `.venv` | `features.check('avif')` → True (libavif en wheel) |

## Goal

Tercer formato en pipeline upload + `<source type="image/avif">` en entrega, con degradación graceful si codec AVIF no disponible.

## Recommended Approach

### 1. Extender dataclass

```python
@dataclass(frozen=True, slots=True)
class OptimizedImageVariants:
    jpeg: bytes
    webp: bytes
    avif: bytes | None = None  # None si codec no disponible o encode falla
```

### 2. Encode AVIF en `optimize_image_variants_for_upload`

- Guard `_avif_codec_available()` → `PIL.features.check('avif')`
- Si disponible: `_encode_under_budget(..., fmt='AVIF', quality_ladder=..., extra={'speed': 6})`
- try/except alrededor del encode; log warning y `avif=None` en fallo
- JPEG/WebP **siempre** generados (sin regresión)

### 3. Helper companion URL

`avif_url_for_jpeg(relative_path: str) -> str | None` — mismo patrón que `webp_url_for_jpeg`, extensión `.avif`.

### 4. Markup `<picture>` progresivo

Orden recomendado (mejor formato primero):

```html
<picture>
  <source type="image/avif" srcset="...">
  <source type="image/webp" srcset="...">
  <img src="...jpeg..." alt="...">
</picture>
```

Actualizar `build_responsive_image_html` y macro `responsive_image` en `templates/macros/images.html`.

Registrar `avif_url_for_jpeg` como `@app.template_global` en `app.py` (paridad con webp).

### 5. Upload admin

Tras escribir `.webp`, escribir `{uuid}.avif` si `variants.avif` no es None; OSError → warning (mismo patrón webp).

Respuesta JSON sigue siendo URL JPEG únicamente (EasyMDE contract).

### 6. Tests

| Área | Casos |
|------|-------|
| `test_image_helpers.py` | encode AVIF cuando codec ok; `_assert_avif`; `avif_url_for_jpeg` |
| `test_markdown_helpers.py` | picture con avif+webp cuando ambos companions |
| `test_responsive_image_macro.py` | macro emite `image/avif` |
| `test_admin_upload.py` | `.avif` en disco cuando codec ok (`pytest.importorskip` o skip condicional) |

Tests AVIF: usar `pytest.mark.skipif(not avif_available, reason='...')` para CI sin libavif.

### 7. Sin cambios

- URLs almacenadas en Markdown (siguen siendo `.jpg`)
- Uploads históricos (no re-proceso)
- `ALLOWED_IMAGE_EXTENSIONS` (AVIF es output, no input)

## Pitfalls

| Riesgo | Mitigación |
|--------|------------|
| CI Alpine sin libavif | skipif + avif=None graceful |
| AVIF > budget 200KB | Misma escalera calidad; warning over_budget |
| Dataclass breaking callers | Campo opcional con default None; acceso `.avif` explícito |
| Orden sources incorrecto | AVIF antes WebP en HTML |

## Out of Scope

- Re-encode batch histórico
- AVIF en avatars
- Benchmark AVIF (fase 22 cubre rutas; extensión futura opcional)

---
*Phase 23 research complete*
