---
phase: 19-entrega-frontend
plan: 01
subsystem: ui
tags: [webp, picture, jinja2, markdown, performance]

requires:
  - phase: 18-upload-dual-format
    provides: webp_url_for_jpeg companion URL resolver
provides:
  - Macro Jinja responsive_image for blog featured images
  - build_responsive_image_html shared markup builder
  - Markdown post-process emits picture for uploads with WebP companion
affects: [milestone-v1.5-complete, PERF-01c]

tech-stack:
  added: []
  patterns:
    - "Shared Python markup builder consumed by Jinja macro and markdown rewrite"
    - "picture only when webp_url_for_jpeg returns URL; else plain img"

key-files:
  created:
    - templates/macros/images.html
    - tests/unit/templates/test_responsive_image_macro.py
  modified:
    - utils/image_helpers.py
    - utils/markdown_helpers.py
    - app.py
    - templates/blog.html
    - tests/unit/utils/test_markdown_helpers.py

key-decisions:
  - "build_responsive_image_html centralizes picture vs img logic"
  - "Macro and markdown rewrite both use webp_url_for_jpeg for companions"
  - "CSS unchanged — post-featured-image class on img fallback"

patterns-established:
  - "responsive_image macro: external → img; local+webp → picture; else img"
  - "rewrite_markdown_image_urls: full img tag regex + build_responsive_image_html"

requirements-completed: [PERF-01c, PERF-01d]

duration: 15min
completed: 2026-05-21
---

# Phase 19 Plan 01 Summary

**Public blog delivers WebP via `<picture>` in listing and Markdown content with JPEG fallback for all other cases**

## Performance

- **Duration:** ~15 min
- **Started:** 2026-05-21T17:00:00Z
- **Completed:** 2026-05-21T17:15:00Z
- **Tasks:** 2
- **Files modified:** 7

## Accomplishments

- `build_responsive_image_html` and `public_url_to_uploads_relative` in image_helpers
- Macro `responsive_image` in `templates/macros/images.html`; blog.html migrated
- `webp_url_for_jpeg` exposed as Jinja template global
- `rewrite_markdown_image_urls` emits `<picture>` for uploads/*.jpg with WebP companion
- 6 new pytest cases (3 markdown + 3 macro); 56/56 unit tests pass

## Task Commits

1. **Task 1: Helper markup, template global, macro y blog.html** - `be22325` (feat)
2. **Task 2: Post-proceso Markdown picture + tests** - `e21f82b` (feat)

## Files Created/Modified

- `utils/image_helpers.py` - build_responsive_image_html, public_url_to_uploads_relative
- `utils/markdown_helpers.py` - Full img tag regex + picture post-process
- `app.py` - template_global webp_url_for_jpeg
- `templates/macros/images.html` - responsive_image macro
- `templates/blog.html` - Uses macro for featured images
- `tests/unit/utils/test_markdown_helpers.py` - 3 picture rewrite tests
- `tests/unit/templates/test_responsive_image_macro.py` - 3 macro render tests

## Decisions Made

None - followed plan and CONTEXT D-01 through D-14 as specified

## Deviations from Plan

None - plan executed exactly as written

## Issues Encountered

None

## User Setup Required

None

## Next Phase Readiness

- Milestone v1.5 Performance & Media complete after phase verification
- Historical uploads without .webp continue as plain img (progressive enhancement)
- PERF-01 fully satisfied end-to-end: upload → disk → delivery

## Self-Check: PASSED

- pyright utils/image_helpers.py utils/markdown_helpers.py app.py: 0 errors
- pytest tests/unit/: 56 passed
- Key artifacts exist on disk
- Commits present for both tasks

---
*Phase: 19-entrega-frontend*
*Completed: 2026-05-21*
