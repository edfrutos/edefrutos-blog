---
phase: 18-upload-dual-format
plan: 01
subsystem: api
tags: [webp, pillow, flask, upload, image-optimization]

requires:
  - phase: 17-pipeline-webp
    provides: optimize_image_variants_for_upload API (JPEG + WebP bytes)
provides:
  - Dual-format persistence on EasyMDE upload (uuid.jpg + uuid.webp)
  - webp_url_for_jpeg companion URL resolver for phase 19
affects: [19-entrega-frontend, picture-macro, markdown-images]

tech-stack:
  added: []
  patterns:
    - "Existence-on-disk check before url_for for companion WebP"
    - "Graceful WebP write degradation (200 + JPEG if .webp fails)"

key-files:
  created:
    - tests/unit/views/test_admin_upload.py
  modified:
    - utils/image_helpers.py
    - views/admin.py
    - tests/unit/utils/test_image_helpers.py

key-decisions:
  - "Helper scoped to uploads/*.jpg only — avatars and PNG paths return None"
  - "JSON response unchanged — EasyMDE receives JPEG URL only"
  - "Over-budget warnings logged per format (jpeg/webp) not aggregate"

patterns-established:
  - "webp_url_for_jpeg: relative path in, url_for or None out"
  - "upload_image: single optimize call, write jpg then webp with OSError catch"

requirements-completed: [PERF-01, PERF-01d]

duration: 12min
completed: 2026-05-21
---

# Phase 18 Plan 01 Summary

**EasyMDE uploads persist paired JPEG+WebP files with companion URL helper ready for `<picture>` delivery in phase 19**

## Performance

- **Duration:** ~12 min
- **Started:** 2026-05-21T16:30:00Z
- **Completed:** 2026-05-21T16:42:00Z
- **Tasks:** 2
- **Files modified:** 4

## Accomplishments

- `webp_url_for_jpeg` resolves public WebP URL when companion exists on disk
- `upload_image` writes `{uuid}.jpg` + `{uuid}.webp` via `optimize_image_variants_for_upload`
- EasyMDE JSON contract preserved — `data.filePath` remains JPEG URL only
- 7 new unit tests (4 helper + 3 upload integration with tmp_path isolation)

## Task Commits

1. **Task 1: Helper webp_url_for_jpeg y tests unitarios** - `9d7f28e` (feat)
2. **Task 2: upload_image dual-format e integración upload** - `1c699bf` (feat)

## Files Created/Modified

- `utils/image_helpers.py` - Added `webp_url_for_jpeg` with disk existence check
- `views/admin.py` - Dual-format upload with per-format over-budget warnings and graceful WebP failure
- `tests/unit/utils/test_image_helpers.py` - 4 tests for companion URL resolver
- `tests/unit/views/test_admin_upload.py` - 3 tests for admin upload endpoint

## Decisions Made

None - followed plan as specified (CONTEXT D-01 through D-15 honored)

## Deviations from Plan

None - plan executed exactly as written

## Issues Encountered

None

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Phase 19 can consume `webp_url_for_jpeg('uploads/{id}.jpg')` in Jinja `<picture>` macro
- Existing Markdown URLs remain valid (JPEG-only in content)
- No batch re-process needed for historical uploads (companion absent → helper returns None)

## Self-Check: PASSED

- pyright utils/image_helpers.py views/admin.py: 0 errors
- pytest tests/unit/: 50 passed
- Key files exist on disk
- Commits present for both tasks

---
*Phase: 18-upload-dual-format*
*Completed: 2026-05-21*
