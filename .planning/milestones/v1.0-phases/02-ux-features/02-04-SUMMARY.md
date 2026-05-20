---
phase: 02-ux-features
plan: 04
subsystem: api
tags: [pillow, jpeg, image-optimization, easymde, upload]

requires:
  - phase: 02-02
    provides: featured_image_url y extracción Markdown
provides:
  - Helper optimize_image_bytes_for_upload con compresión ≤200KB
  - Pipeline upload EasyMDE que persiste JPEG optimizado
affects:
  - 02-05

tech-stack:
  added: []
  patterns:
    - "Quality ladder JPEG 85→40 con thumbnail 1280px"
    - "Conversión RGBA/LA/P → RGB fondo blanco antes de JPEG"

key-files:
  created:
    - utils/image_helpers.py
  modified:
    - config/config.py
    - views/admin.py

key-decisions:
  - "1280×1280 como máximo de thumbnail (documentado en helper)"
  - "Todos los uploads EasyMDE se guardan como .jpg independientemente del formato original"
  - "Warning en admin cuando el JPEG optimizado supera UPLOAD_OPTIMIZED_MAX_BYTES tras quality 40"

patterns-established:
  - "Optimización en memoria (bytes) sin ficheros temporales en disco"
  - "UPLOAD_OPTIMIZED_MAX_BYTES configurable en Config para REQ IMG-04"

requirements-completed: [IMG-04]

duration: 8min
completed: 2026-05-20
---

# Phase 02 Plan 04: Optimización JPEG Upload Summary

**Pipeline Pillow en upload EasyMDE: redimensiona a 1280px, comprime JPEG con quality ladder hasta ≤200KB y persiste siempre como .jpg**

## Performance

- **Duration:** 8 min
- **Started:** 2026-05-20T17:05:00Z
- **Completed:** 2026-05-20T17:13:00Z
- **Tasks:** 2
- **Files modified:** 3

## Accomplishments

- Constante `UPLOAD_OPTIMIZED_MAX_BYTES = 200_000` en configuración (REQ IMG-04)
- Helper reutilizable `optimize_image_bytes_for_upload` con conversión RGB, thumbnail y quality ladder
- Integración en `upload_image` manteniendo contrato JSON EasyMDE y CSRF existente
- Tests funcionales 29/29 pasando, incluyendo upload y validación de imagen inválida

## Task Commits

Each task was committed atomically:

1. **Task 1: utils/image_helpers.py — JPEG optimizado ≤200KB** - `6027b1b` (feat)
2. **Task 2: Integrar optimización en upload_image** - `ba9eb7c` (feat)

**Plan metadata:** `71ee841` (docs: complete plan)

## Files Created/Modified

- `utils/image_helpers.py` - Helper de optimización JPEG con quality ladder y conversión RGB
- `config/config.py` - `UPLOAD_OPTIMIZED_MAX_BYTES` documentado para IMG-04
- `views/admin.py` - Pipeline verify → optimize → write `.jpg` en upload EasyMDE

## Decisions Made

- Thumbnail máximo 1280×1280 (prioridad peso ≤200KB sobre resolución fija)
- Extensión de salida forzada a `.jpg` para coherencia MIME tras pipeline JPEG
- Logging de warning en capa admin (no en helper) cuando supera umbral tras quality mínima 40

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Import User eliminado accidentalmente**
- **Found during:** Task 2 (integración upload_image)
- **Issue:** StrReplace sustituyó `from models.user import User` en lugar de añadir import del helper
- **Fix:** Restaurado import de User junto al nuevo import de image_helpers
- **Files modified:** views/admin.py
- **Verification:** test_functional.py 29/29 pasando
- **Committed in:** ba9eb7c (Task 2 commit)

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** Fix necesario para correctitud; sin cambio de scope.

## Issues Encountered

None beyond the import fix above.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- IMG-04 cumplido en servidor para uploads EasyMDE
- Plan 02-05 puede continuar con formulario de contacto sin dependencia de este plan

## Self-Check: PASSED

- FOUND: utils/image_helpers.py
- FOUND: config/config.py (UPLOAD_OPTIMIZED_MAX_BYTES)
- FOUND: views/admin.py (image_helpers integration)
- FOUND: 6027b1b
- FOUND: ba9eb7c

---
*Phase: 02-ux-features*
*Completed: 2026-05-20*
