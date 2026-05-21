# Phase 19: Entrega frontend - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-21
**Phase:** 19-entrega-frontend
**Areas discussed:** Imágenes Markdown, Imágenes destacadas listado, Alcance templates, Sin companion WebP

---

## Imágenes en contenido Markdown

| Option | Description | Selected |
|--------|-------------|----------|
| Post-proceso en rewrite_markdown_image_urls | Tras HTML, reemplazar img locales por picture | ✓ |
| Nuevo paso dedicado | Función separada desde filter markdown | |
| Tú decides | Claude elige según código | |

**User's choice:** Post-proceso en `rewrite_markdown_image_urls`

| Option | Description | Selected |
|--------|-------------|----------|
| Solo img sin cambios para externas | http/https/data sin picture | ✓ |
| Omitir externas del post-proceso | |
| Tú decides | |

**User's choice:** URLs externas → `<img>` simple

| Option | Description | Selected |
|--------|-------------|----------|
| Solo uploads/*.jpg con companion | Alineado con webp_url_for_jpeg | ✓ |
| Cualquier /static/*.jpg | |
| Tú decides | |

**User's choice:** Solo `uploads/*.jpg`

| Option | Description | Selected |
|--------|-------------|----------|
| Mantener drop si falta fichero | Política actual rewrite | ✓ |
| Conservar img roto | |
| Tú decides | |

**User's choice:** Eliminar img sin fichero (comportamiento actual)

---

## Imágenes destacadas en listado

| Option | Description | Selected |
|--------|-------------|----------|
| Macro Jinja reutilizable | macros.html + blog.html | ✓ |
| Inline solo blog.html | |
| Tú decides | |

**User's choice:** Macro Jinja

| Option | Description | Selected |
|--------|-------------|----------|
| Mantener lazy + dimensiones actuales | loading lazy, 400x300 | ✓ |
| Primera card eager | LCP optimization | |
| Tú decides | |

**User's choice:** Lazy en todas las cards

| Option | Description | Selected |
|--------|-------------|----------|
| img simple para URL externa | Sin picture | ✓ |
| Asumir siempre local | |
| Tú decides | |

**User's choice:** Externas → img simple

| Option | Description | Selected |
|--------|-------------|----------|
| Clase en img fallback | post-featured-image en img | ✓ |
| Clase en picture | Requiere CSS change | |
| Tú decides | |

**User's choice:** Clase en `<img>`

---

## Alcance de templates

| Option | Description | Selected |
|--------|-------------|----------|
| Solo listado + cuerpo post | blog.html + post_detail markdown | ✓ |
| Incluir index.html | |
| Tú decides | |

**User's choice:** blog + contenido post

| Option | Description | Selected |
|--------|-------------|----------|
| Admin fuera de alcance | |
| Incluir admin preview | |
| Fuera de alcance (recomendado) | ✓ |

**User's choice:** Sin admin

| Option | Description | Selected |
|--------|-------------|----------|
| Avatars fuera de alcance | ✓ |
| Incluir avatars | |
| Tú decides | |

**User's choice:** Sin avatars

---

## Sin companion WebP

| Option | Description | Selected |
|--------|-------------|----------|
| img JPEG simple | Sin wrapper picture | ✓ |
| Siempre picture con un img | |
| Tú decides | |

**User's choice:** `<img>` simple sin companion

| Option | Description | Selected |
|--------|-------------|----------|
| Markup estándar con type=image/webp | source + img fallback | ✓ |
| Sin type en source | |
| Tú decides | |

**User's choice:** Markup estándar

| Option | Description | Selected |
|--------|-------------|----------|
| Preservar alt y class | attr_list {.center} etc. | ✓ |
| Alt vacío aceptable | |
| Tú decides | |

**User's choice:** Preservar atributos img

---

## Claude's Discretion

- Ubicación archivo macro
- Factorización rewrite_markdown_image_urls
- Derivación path relativo para webp_url_for_jpeg
- Detalle de tests unitarios/E2E

## Deferred Ideas

- Admin preview con picture
- Avatars dual-format en contenido
- Primera card eager para LCP
- Index.html y otras páginas
