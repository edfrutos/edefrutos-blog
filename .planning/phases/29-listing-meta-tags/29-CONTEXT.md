# Phase 29: Listing meta tags - Context

**Gathered:** 2026-05-26
**Status:** Ready for execution (auto defaults)

<domain>
## Phase Boundary

Meta Open Graph y Twitter Card en `/blog` (home del sitio tras redirect). Reutiliza `seo_helpers` y `DEFAULT_OG_IMAGE`. Sin JSON-LD.

</domain>

<decisions>
## Implementation Decisions

- **D-01:** `og:type` = `website` en listado (no `article`).
- **D-02:** Título OG/Twitter: `EdeFrutos Blog` (configurable vía `SITE_META_TITLE`).
- **D-03:** Descripción: texto fijo del sitio truncado a 160 chars (`SITE_META_DESCRIPTION`).
- **D-04:** `og:url` = `absolute_url(url_for('main.blog'))`.
- **D-05:** `og:image` / `twitter:image` = `default_og_image_url()` (`DEFAULT_OG_IMAGE`).
- **D-06:** Helpers en `utils/seo_helpers.py`; expuestos como template globals en `app.py`.

</decisions>

---

*Phase: 29-listing-meta-tags*
