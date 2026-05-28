# Phase 31: WebSite JSON-LD - Discussion Log

> **Audit trail only.** Decisions in CONTEXT.md.

**Date:** 2026-05-28
**Phase:** 31-WebSite JSON-LD
**Areas discussed:** Schema shape, Extra fields, Route scope, Pagination

---

## Schema shape

| Option | Description | Selected |
|--------|-------------|----------|
| WebSite solo | Objeto simple name/url/description | |
| @graph WebSite + CollectionPage | Identidad sitio + página listado enlazadas | ✓ |
| Claude decides | Mínimo que cumpla SEO-07b | |

**User's choice:** @graph con WebSite + CollectionPage

---

## Extra fields

| Option | Description | Selected |
|--------|-------------|----------|
| Mínimo SEO-07b + inLanguage | Sin imagen ni SearchAction | |
| Con imagen OG | default_og_image_url() en WebSite | ✓ |
| Con SearchAction | potentialAction ficticio | |
| inLanguage + imagen | Sin SearchAction | |

**User's choice:** inLanguage + imagen (default_og_image_url)

---

## Route scope

| Option | Description | Selected |
|--------|-------------|----------|
| Solo /blog | Canonical y meta OG del listado | ✓ |
| También / | Duplicaría en redirect | |
| Todas públicas | Fuera de alcance | |

**User's choice:** Solo `blog.html`

---

## Pagination

| Option | Description | Selected |
|--------|-------------|----------|
| Solo página 1 | WebSite no cambia por paginación | ✓ |
| Todas las páginas | Mismo graph en ?page=N | |
| CollectionPage por página | URL con page=N | |

**User's choice:** JSON-LD solo en `posts.page == 1`

## Deferred Ideas

- SearchAction, BreadcrumbList, Organization publisher, JSON-LD en otras rutas
