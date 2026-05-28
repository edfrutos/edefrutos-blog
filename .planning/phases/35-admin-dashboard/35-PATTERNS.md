# Phase 35: Admin Dashboard — Pattern Map

**Mapped:** 2026-05-28

## Reference Implementation

| Pattern | Source |
|---------|--------|
| Page header | `templates/auth/profile.html` → `page_header` macro |
| Empty state | `templates/macros/ui.html` → `empty_state` |
| Admin table prep | `.planning/phases/32-ui-foundation/32-UI-SPEC.md` → `.admin-table`, `.card--flush` |

## Target Template

**File:** `templates/admin/dashboard.html` (~93 lines, inline styles + emojis)

## Backend vars (read-only)

| Var | Usage |
|-----|--------|
| `posts` | ordered desc; slice `[:10]` and `[10:]` |
| `published` | count published |
| `pending_users` | stat card + conditional link |

## Route for Tests

| Template | GET path | Auth |
|----------|----------|------|
| dashboard | `/admin/` | `@admin_required` — `logged_in_client` (admin seed) |

## DRY pattern for table rows

Use inline Jinja macro `post_row(post)` in `dashboard.html` for both visible and `<details>` tables.

## Files to Modify

| File | Changes |
|------|---------|
| `static/css/app.css` | +Admin Dashboard section |
| `templates/admin/dashboard.html` | full migration |
| `tests/unit/views/test_admin_dashboard_template.py` | new |

---

*Phase: 35-admin-dashboard*
