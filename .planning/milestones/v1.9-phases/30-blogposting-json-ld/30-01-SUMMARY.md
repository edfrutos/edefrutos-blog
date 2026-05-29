---
phase: 30-blogposting-json-ld
plan: 01
subsystem: seo
tags: [json-ld, schema.org, BlogPosting, seo_helpers, flask, jinja]

requires:
  - phase: 25-social-meta-tags
    provides: post_meta_description, post_social_image_url, OG meta en post_detail
  - phase: 29-listing-meta-tags
    provides: site_meta helpers, bloque meta en templates
provides:
  - post_blogposting_json_ld() helper reutilizando meta OG
  - Bloque structured_data en base.html
  - JSON-LD BlogPosting en post_detail.html
  - Tests unitarios + integración HTML
affects: [31-website-json-ld, 39-public-polish]

tech-stack:
  added: []
  patterns:
    - "Helper dict JSON-LD en seo_helpers.py + | tojson en Jinja"
    - "Bloque {% block structured_data %} extensible para fase 31"

key-files:
  created: []
  modified:
    - utils/seo_helpers.py
    - app.py
    - templates/base.html
    - templates/post_detail.html
    - tests/unit/utils/test_seo_helpers.py
    - tests/unit/views/test_post_meta.py

key-decisions:
  - "Person author con solo name (full_name); sin url de perfil"
  - "Paridad OG ↔ JSON-LD vía mismos helpers"
  - "Campos extra opcionales (mainEntityOfPage, inLanguage) coexisten sin bloquear SEO-07"

patterns-established:
  - "structured_data block en head para JSON-LD por template"
  - "_iso8601_utc() para fechas Schema.org"

requirements-completed: [SEO-07]

duration: 5min
completed: 2026-05-27
---

# Phase 30: BlogPosting JSON-LD Summary

**JSON-LD BlogPosting en detalle de post reutilizando post_meta_description, post_social_image_url y bloque structured_data**

## Performance

- **Duration:** ~5 min (verificación; implementación ya existía de v1.9)
- **Tasks:** 2/2 verificadas
- **Files modified:** 0 (esta ejecución solo documentación)

## Accomplishments

- Helper `post_blogposting_json_ld()` con campos SEO-07 y paridad OG
- Script `application/ld+json` en `post_detail.html` vía bloque `structured_data`
- Template global registrado en `app.py`
- 20 tests SEO (helpers + meta/JSON-LD) y 139 tests unitarios en verde

## Task Commits

Implementación entregada previamente (v1.9, 2026-05-28). Esta ejecución verificó criterios del plan sin cambios de código.

**Plan metadata:** `74af5a7` (docs: plan) · Summary: pendiente commit

## Files Created/Modified

- `utils/seo_helpers.py` — `_iso8601_utc`, `post_blogposting_json_ld`
- `templates/base.html` — `{% block structured_data %}`
- `templates/post_detail.html` — script JSON-LD
- `app.py` — template global
- `tests/unit/utils/test_seo_helpers.py` — `test_post_blogposting_json_ld_fields`
- `tests/unit/views/test_post_meta.py` — `test_post_detail_emits_blogposting_json_ld`

## Decisions Made

None — código alineado con plan y CONTEXT; campos extra `mainEntityOfPage` e `inLanguage` aceptables según nota del plan.

## Deviations from Plan

None — plan ejecutado (verificación). Implementación ya cumplía acceptance criteria.

## Issues Encountered

None

## User Setup Required

None

## Verification

| Check | Result |
|-------|--------|
| `pytest tests/unit/utils/test_seo_helpers.py tests/unit/views/test_post_meta.py` | 20 passed |
| Regresión `tests/unit/` | 139 passed |

## Next Phase Readiness

- Phase 31 (WebSite JSON-LD) también implementada en codebase
- Bloque `structured_data` listo para reutilización

---
*Phase: 30-blogposting-json-ld*
*Completed: 2026-05-27*
