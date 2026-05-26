# Phase 26 Summary — OG image pipeline

**Completed:** 2026-05-26  
**Requirements:** PERF-02 ✓, PERF-02b ✓

## Delivered

| Artifact | Purpose |
|----------|---------|
| `utils/og_image.py` | `generate_og_jpeg_bytes`, `og_url_for_jpeg`, `sync_post_og_image`, companion path helpers |
| `utils/seo_helpers.py` | `post_social_image_url` prioriza companion `.og.jpg` → featured → default |
| `views/admin.py` | OG en `upload_image`; `sync_post_og_image` tras guardar post |
| `tests/unit/utils/test_og_image.py` | 4 tests (dimensiones, URL, sync) |
| Tests actualizados | `test_seo_helpers`, `test_post_meta`, `test_admin_upload` |
| `pyrightconfig.json` | `utils/og_image.py` en strict list |

## Verification

| Check | Result |
|-------|--------|
| `pyright utils/og_image.py utils/seo_helpers.py views/admin.py` | 0 errors |
| `pytest tests/unit/` (sin e2e/benchmarks) | 87 passed |

## Notes

- Companion `{uuid}.og.jpg` 1200×630 (center crop cover) se genera en upload y al guardar post con featured JPEG local
- Fallos de escritura OG no bloquean CMS (`og_write_failed`, `og_sync_failed`)
- Sin backfill histórico (política v1.5/v1.6)
- Tests usan nombres de fichero únicos para evitar `.og.jpg` residual en `static/uploads/`

---
*Phase 26 complete*
