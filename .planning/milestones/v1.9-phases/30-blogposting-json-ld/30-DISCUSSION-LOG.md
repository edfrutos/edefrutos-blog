# Phase 30: BlogPosting JSON-LD - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-28
**Phase:** 30-BlogPosting JSON-LD
**Mode:** auto (/gsd-next → discuss-phase --auto)
**Areas discussed:** Implementation location, Schema fields, Template placement, Tests

---

## Implementation location

| Option | Description | Selected |
|--------|-------------|----------|
| Python helper in seo_helpers.py | Dict builder + tojson in template; unit-testable | ✓ |
| Inline Jinja dict in template | Faster to write; harder to test | |
| Separate json_ld.py module | Extra file for one schema type | |

**User's choice:** Python helper in `utils/seo_helpers.py` (recommended)
**Notes:** [auto] Matches existing SEO helper pattern from phases 25/29.

---

## Author representation

| Option | Description | Selected |
|--------|-------------|----------|
| Person object with name | Schema.org recommended for BlogPosting | ✓ |
| Plain string author | Simpler but less rich | |
| Omit author | Fails SEO-07 minimum fields | |

**User's choice:** Person with `name` from `post.author.full_name`

---

## JSON-LD placement in HTML

| Option | Description | Selected |
|--------|-------------|----------|
| New structured_data block in base.html | Reusable for Phase 31 WebSite | ✓ |
| Inside existing meta block | Fewer template changes | |
| Before closing body | Valid but non-standard for JSON-LD | |

**User's choice:** `{% block structured_data %}` in `<head>` after meta block

---

## Publisher / graph complexity

| Option | Description | Selected |
|--------|-------------|----------|
| Single BlogPosting object only | Minimal scope for SEO-07 | ✓ |
| BlogPosting + Organization publisher | Richer; deferred | |
| @graph with multiple types | Overkill for this phase | |

**User's choice:** Single BlogPosting; no publisher in phase 30

---

## Claude's Discretion

- ISO date formatting (Z suffix vs offset)

## Deferred Ideas

- BreadcrumbList, Organization publisher, WebSite graph — Phase 31 or backlog SEO-09
