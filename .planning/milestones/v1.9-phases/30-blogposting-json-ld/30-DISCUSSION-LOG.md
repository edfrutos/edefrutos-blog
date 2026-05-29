# Phase 30: BlogPosting JSON-LD - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-27
**Phase:** 30-BlogPosting JSON-LD
**Areas discussed:** Author, Schema fields, JSON generation, OG consistency

---

## Author representation

| Option | Description | Selected |
|--------|-------------|----------|
| Person with `name` only | `full_name` del autor; sin url (no hay perfil público) | ✓ |
| Person + `alternateName` | Incluir username | |
| Organization | Nombre del sitio como autor | |

**User's choice:** Person con solo `name` (full_name)
**Notes:** Coherente con template actual; no existe `/author/` route.

---

## Schema field scope

| Option | Description | Selected |
|--------|-------------|----------|
| Minimum SEO-07 | headline, description, url, image, dates, author | ✓ |
| Minimum + publisher + inLanguage | Extra campos Google-friendly | |
| Extended | keywords, mainEntityOfPage, articleBody snippet | |

**User's choice:** Mínimo SEO-07 únicamente
**Notes:** Sin publisher, keywords ni inLanguage en esta fase.

---

## JSON generation location

| Option | Description | Selected |
|--------|-------------|----------|
| Helper in `utils/seo_helpers.py` | Paridad con OG helpers, testeable | ✓ |
| New `utils/json_ld.py` module | Separación de concerns | |
| Inline Jinja in template | dict + `\|tojson` en template | |

**User's choice:** Helper Python en `seo_helpers.py`

---

## OG ↔ JSON-LD consistency

| Option | Description | Selected |
|--------|-------------|----------|
| Same helpers as OG | Reutilizar post_meta_description, post_social_image_url, canonical URL | ✓ |
| Same helpers + explicit parity tests | Tests que comparen OG y JSON-LD en HTML | |
| Independent logic | Helper JSON-LD puede divergir | |

**User's choice:** Mismos helpers que OG (sin tests de paridad explícitos)

---

## Claude's Discretion

- Nombre del helper, serialización en template, fallback datePublished, ubicación exacta del script tag.

## Deferred Ideas

- publisher Organization, keywords/tags, BreadcrumbList, perfil público de autor, WebSite JSON-LD (Phase 31)
