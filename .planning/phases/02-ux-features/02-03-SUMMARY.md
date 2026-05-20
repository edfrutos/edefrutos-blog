---
phase: 02-ux-features
plan: 03
subsystem: ui
tags: [jinja2, css, flexbox, lazy-loading, featured-image]

requires:
  - phase: 02-ux-features
    provides: Post.featured_image_url con resolución manual/Markdown (plan 02-02)
provides:
  - Listado blog con layout 40/60 imagen-texto en desktop
  - Placeholder visual «Sin imagen» + emoji cuando no hay URL efectiva
  - Lazy loading nativo y dimensiones declaradas en imágenes del listado
affects: [02-04, 02-05]

tech-stack:
  added: []
  patterns: [post-card-content flex 40/60, placeholder aspect-ratio 16/9, responsive column ≤640px]

key-files:
  created: []
  modified:
    - templates/blog.html
    - templates/base.html

key-decisions:
  - "Lazy en todas las imágenes del listado paginado (default UI-SPEC, sin excepción LCP en card 1)"
  - "Placeholder con role=img y aria-label según contrato de accesibilidad"

patterns-established:
  - "Patrón card listado: .post-card-content > imagen|placeholder + .post-card-text con metadata/título/resumen/CTA"
  - "Patrón responsive: extender @media (max-width: 640px) existente sin nuevo breakpoint"

requirements-completed: [IMG-02, IMG-03, IMG-04, IMG-05]

duration: 5min
completed: 2026-05-20
---

# Fase 2 Plan 03: Cards del listado con imagen destacada — Resumen

**Listado público con layout flex 40/60, lazy loading nativo y placeholder «Sin imagen» alineado al contrato UI-SPEC**

## Rendimiento

- **Duración:** 5 min
- **Iniciado:** 2026-05-20T16:55:07Z
- **Completado:** 2026-05-20T17:00:00Z
- **Tareas:** 2/2
- **Archivos modificados:** 2

## Logros

- Cards del blog reestructuradas con `.post-card-content` y bifurcación `featured_image_url` vs placeholder
- CSS global en `base.html` para proporción 40/60 desktop y columna vertical en ≤640px
- Atributos `loading="lazy"`, `width="400"`, `height="300"` en todas las imágenes del listado
- Copy y accesibilidad del placeholder: 🖼️, «Sin imagen», `role="img"`, `aria-label`

## Commits por tarea

1. **Task 1: Reestructurar cards en blog.html** — `e0fee3d` (feat)
2. **Task 2: CSS post-card en base.html** — `55c7d4a` (feat)

**Metadatos del plan:** (ver commit docs tras cierre)

## Archivos creados/modificados

- `templates/blog.html` — Markup post-card con imagen/placeholder y texto en `.post-card-text`
- `templates/base.html` — Estilos `.post-card-content`, `.post-featured-image`, `.post-card-placeholder` + media query 640px

## Decisiones tomadas

- Se mantuvo `margin-bottom: 20px` en el `<article>` (legado UI-SPEC)
- CTA secundario «Leer →` sin cambios; paginación intacta
- Sin filtro `|e` adicional en `src` — Jinja escapa atributos por defecto; URLs desde capa admin (T-02-03-01)

## Desviaciones del plan

Ninguna — el plan se ejecutó tal como estaba escrito.

## Problemas encontrados

Ninguno.

## Configuración manual requerida

Ninguna — no hay servicios externos ni variables nuevas.

## Preparación para la siguiente fase

- Listado listo para validación visual y UAT de IMG-02 a IMG-05
- Plan 02-04 puede añadir enlace Contacto en navbar y formulario sin conflictos con estas clases

## Self-Check: PASSED

- FOUND: templates/blog.html
- FOUND: templates/base.html
- FOUND: e0fee3d
- FOUND: 55c7d4a

---
*Fase: 02-ux-features*
*Completado: 2026-05-20*
