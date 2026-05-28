# Phase 31: WebSite JSON-LD — Research

**Researched:** 2026-05-28
**Status:** Complete

## RESEARCH COMPLETE

## Decision: @graph WebSite + CollectionPage

**Chosen:** Objeto raíz con `@context` + `@graph` de dos nodos enlazados por `@id` e `isPartOf`.

**Rationale:**
- SEO-07b permite WebSite o CollectionPage + WebSite en graph.
- CollectionPage describe la página listado; WebSite la identidad global.
- Google acepta graphs con referencias cruzadas `@id`.

**Structure:**
```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "WebSite",
      "@id": "https://example.com/blog#website",
      "url": "...",
      "name": "...",
      "description": "...",
      "image": "...",
      "inLanguage": "es-ES"
    },
    {
      "@type": "CollectionPage",
      "@id": "https://example.com/blog#webpage",
      "url": "...",
      "name": "...",
      "description": "...",
      "inLanguage": "es-ES",
      "isPartOf": { "@id": "https://example.com/blog#website" }
    }
  ]
}
```

## Decision: Helper site_listing_json_ld()

**Chosen:** Función sin argumentos en `utils/seo_helpers.py`, reutilizando helpers existentes.

**Rationale:** Paridad con `post_blogposting_json_ld(post)`; datos idénticos a meta OG del listado.

## Decision: Emisión condicional paginación

**Chosen:** JSON-LD solo cuando `posts.page == 1` en `blog.html`.

**Rationale:** Identidad del sitio no varía por página; evita duplicar graph en URLs paginadas.

## Decision: Campo image en WebSite

**Chosen:** `default_og_image_url()` como `image` (no `logo` Organization).

**Rationale:** Paridad con og:image del listado (fase 29); sin publisher Organization en scope.

## Decision: Tests paginación

**Chosen:** Crear ≥6 posts publicados en test (per_page=5) para GET `/blog?page=2` sin JSON-LD.

## References

- [Schema.org WebSite](https://schema.org/WebSite)
- [Schema.org CollectionPage](https://schema.org/CollectionPage)
- `.planning/phases/31-website-json-ld/31-CONTEXT.md`
- `.planning/phases/30-blogposting-json-ld/30-01-SUMMARY.md`
