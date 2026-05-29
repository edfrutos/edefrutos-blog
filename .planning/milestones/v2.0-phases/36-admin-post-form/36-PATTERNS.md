# Phase 36: Admin Post Form — Pattern Map

**Mapped:** 2026-05-28

## Reference Implementation

| Pattern | Source |
|---------|--------|
| Page header | `templates/admin/dashboard.html` → `page_header` + Volver |
| CSS section append | `.planning/phases/35-admin-dashboard/35-01-PLAN.md` → after Admin Dashboard |
| Regression tests | `tests/unit/views/test_admin_dashboard_template.py` |
| Form cards | `templates/auth/profile.html` → `.card`, `.form-group` |

## Target Template

**File:** `templates/admin/post_form.html` (~365 lines)

**Debt:** embedded `<style>` (~95 lines), 8+ `style=`, emojis in buttons/help/modal JS, dynamic modal DOM

## Backend (read-only)

| Route | Path | Method |
|-------|------|--------|
| post_new | `/admin/post/new` | GET/POST |
| post_edit | `/admin/post/<id>/edit` | GET/POST |
| upload_image | `/admin/upload-image` | POST (JSON) |

**Template var:** `post` — `None` on new, `Post` on edit

## CDN (keep in template)

- easymde.min.css / easymde.min.js
- fontawesome-free@6.5.1 (toolbar only)

## JS contract (preserve behavior)

- EasyMDE init config unchanged (toolbar, autosave, CSRF upload)
- `showImagePositionModal(path, alt)` → toggle `#imgPosModal.is-open`, set `#imgPosAlt`, wire `[data-pos]` buttons
- No `createElement` / `innerHTML` for modal

## Files to Modify

| File | Changes |
|------|---------|
| `static/css/app.css` | +Post Form, +EasyMDE, +img-pos-modal |
| `templates/admin/post_form.html` | full migration |
| `tests/unit/views/test_post_form_template.py` | new |

---

*Phase: 36-admin-post-form*
