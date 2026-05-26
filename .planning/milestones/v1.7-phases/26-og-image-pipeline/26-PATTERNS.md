# Phase 26: OG image pipeline — Pattern Map

**Mapped:** 2026-05-26  
**Files analyzed:** 6  
**Analogs found:** 5 / 6

## Resumen ejecutivo

La fase 26 sigue el patrón de companions de fases 17–23 (`.webp`, `.avif`) aplicado a `.og.jpg` con dimensiones fijas 1200×630, y conecta a la capa SEO de fase 25 vía `post_social_image_url`.

---

## File Classification

| New/Modified File | Role | Closest Analog | Match Quality |
|-------------------|------|--------------|---------------|
| `utils/og_image.py` | utility | `utils/image_helpers.py` (webp/avif companions) | partial |
| `utils/seo_helpers.py` | utility | fase 25 `post_social_image_url` | exact |
| `views/admin.py` | route handler | upload_image webp/avif write block | exact |
| `views/admin.py` post save | route handler | post_edit commit (add hook) | partial |
| `tests/unit/utils/test_og_image.py` | unit-tests | `test_image_helpers.py` | partial |
| `tests/unit/views/test_post_meta.py` | unit-tests | fase 25 meta tests | exact |

---

## Pattern Assignments

### `utils/og_image.py` — generación y lookup

**Analog:** `_companion_url_for_jpeg` + `webp_url_for_jpeg`

```115:127:utils/image_helpers.py
def _companion_url_for_jpeg(relative_path: str, extension: str) -> str | None:
    if not relative_path.startswith('uploads/') or not relative_path.lower().endswith('.jpg'):
        return None
    companion_rel = f'{relative_path[:-4]}.{extension}'
    ...
    return url_for('static', filename=companion_rel)
```

**Patrón OG:** companion_rel = `f'{relative_path[:-4]}.og.jpg'` (no confundir con ext simple `.webp`).

**Analog encode:** `_to_rgb` + `thumbnail`/`crop` en `optimize_image_variants_for_upload` — OG usa crop fijo 1200×630, no presupuesto 200KB.

---

### `views/admin.py` — upload_image

**Analog:** bloque webp/avif post-JPEG (L391–403)

```391:403:views/admin.py
    with open(os.path.join(upload_folder, jpg_name), 'wb') as out:
        out.write(variants.jpeg)
    try:
        with open(os.path.join(upload_folder, webp_name), 'wb') as out:
            out.write(variants.webp)
    except OSError as e:
        logger.warning('webp_write_failed', error=str(e))
```

**Patrón OG:** tercer write `{file_id}.og.jpg` desde `generate_og_jpeg_bytes(variants.jpeg)` en try/except `og_write_failed`.

---

### `views/admin.py` — post_new / post_edit

**Analog:** ninguno exacto — añadir tras `db.session.commit()`:

```python
try:
    sync_post_og_image(post)
except Exception as e:
    current_app.logger.warning('og_sync_failed', error=str(e), post_id=post.id)
```

No rollback del post si OG falla (D-11).

---

### `utils/seo_helpers.py` — post_social_image_url

**Analog:** fase 25 implementación actual + `webp_url_for_jpeg` lookup pattern

**Patrón objetivo:**
1. Featured externa → return as-is
2. Featured local → si `og_url_for_jpeg(rel)` → `absolute_url(og_path)`
3. Else → `absolute_url(featured)`
4. No featured → `default_og_image_url()`

---

### Tests

**Analog:** `tests/unit/views/test_post_meta.py` (fase 25)

Extender con fixture que crea `.jpg` + `.og.jpg` y assert meta contiene `og-default` replaced by `.og.jpg`.

**Analog upload:** `tests/unit/views/test_admin_upload.py` — optional assert tercer file `.og.jpg` en tmp_path.

---

## Anti-Patterns

| Anti-pattern | Why avoid |
|--------------|-----------|
| Regenerar OG en cada GET post | Costoso; generar solo upload/save |
| Usar featured URL sin comprobar companion | PERF-02b exige OG optimizado |
| Bloquear save si OG falla | D-11 degradación graceful |
| Backfill masivo | Out of scope REQUIREMENTS |

---
*Phase: 26-og-image-pipeline*
