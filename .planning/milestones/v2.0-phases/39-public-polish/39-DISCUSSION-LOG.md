# Phase 39: Public Polish - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-29
**Phase:** 39-Public Polish
**Areas discussed:** Blog listing, Error pages, Contact form, CSS architecture + scope

---

## Blog listing

| Option | Description | Selected |
|--------|-------------|----------|
| Mantener layout actual (40/60) | Imagen 40% + texto 60% | ✓ |
| Apilar en móvil | Desktop actual; imagen arriba en móvil | |
| Priorizar texto | Imagen más pequeña o debajo del título | |

| Option | Description | Selected |
|--------|-------------|----------|
| Quitar todas las flechas | Leer, Anterior, Siguiente sin flechas | ✓ |
| Solo quitar en Leer | Mantener ← → en paginación | |
| Mantener todas | Flechas en CTAs y paginación | |

| Option | Description | Selected |
|--------|-------------|----------|
| Autor prominente | Autor visible; fecha/vistas secundarios | ✓ |
| Mantener actual | Fecha+vistas arriba, autor abajo | |
| Línea compacta | Una línea metadatos bajo título | |

| Option | Description | Selected |
|--------|-------------|----------|
| Macro empty_state | Como admin, título «Aún no hay artículos» | ✓ |
| Card empty-state | Mantener .card.empty-state sin inline | |
| Solo texto | Centrado minimal sin icon box | |

**User's choice:** Layout split 40/60; sin flechas decorativas; autor prominente; macro empty_state.

---

## Error pages

| Option | Description | Selected |
|--------|-------------|----------|
| .empty-state__icon con código | 404, 403, 500 — sin emoji | ✓ |
| Sin icono | Solo título + mensaje | |
| Código display grande | Número error tipografía display | |

| Option | Description | Selected |
|--------|-------------|----------|
| Card centrada ~500px | Como ahora, con clases CSS | ✓ |
| empty_state ancho completo | Dentro de .page-wrapper | |
| Sin card | Bloque centrado tipografía brand | |

| Option | Description | Selected |
|--------|-------------|----------|
| Solo «Ir al blog» | Sin history.back | ✓ |
| Blog + Página anterior | Dos botones | |
| Primario + enlace Volver | Botón + link texto | |

| Option | Description | Selected |
|--------|-------------|----------|
| Warning card rate_limit | Tokens --warning-* | ✓ |
| Igual que 403 | Misma plantilla acceso/límite | |
| Banner flash | Sin código HTTP | |

**User's choice:** Icon box con código; card centrada; solo CTA Ir al blog; rate_limit warning card.

---

## Contact form

| Option | Description | Selected |
|--------|-------------|----------|
| Macro page_header | Fuera de card | ✓ |
| Tipografía in-card | .page-title + lead dentro card | |
| .public-page-header | Bloque custom sin macro | |

| Option | Description | Selected |
|--------|-------------|----------|
| Formulario ~560px | Centrado, íntimo | ✓ |
| Ancho lectura ~900px | content-max natural | |
| Card ancho completo | Como ahora | |

| Option | Description | Selected |
|--------|-------------|----------|
| .form-hint | Para hints y auxiliares | ✓ |
| small.text-muted | Sin nueva clase | |

| Option | Description | Selected |
|--------|-------------|----------|
| .visually-hidden | Reemplaza display:none honeypot | ✓ |
| .form-honeypot | Clase dedicada off-screen | |
| .hidden utility | Si existe en CSS | |

**User's choice:** page_header fuera de card; form estrecho ~560px; .form-hint; .visually-hidden honeypot.

---

## CSS architecture + scope

| Option | Description | Selected |
|--------|-------------|----------|
| Extender existentes + mínimo .public-* | .post-card-*, .article-*, etc. | ✓ |
| Sección .public-* completa | Todo naming nuevo | |
| Híbrido explícito | .public-* solo error/contact/rate_limit | |

| Option | Description | Selected |
|--------|-------------|----------|
| /* Public */ tras Admin & Auth | Al final app.css | ✓ |
| Reagrupar blog existente | Sin mover admin | |

| Option | Description | Selected |
|--------|-------------|----------|
| post_detail polish completo | Flechas, espaciado footer, inline form | ✓ |
| Solo inline form | Mínimo cambio | |
| No tocar post_detail | Ya pulido | |

| Option | Description | Selected |
|--------|-------------|----------|
| Mejorar hero editorial | Sin cambiar copy | ✓ |
| Solo verificar tokens | Sin cambios estructurales | |
| Index fuera de scope | Ya limpio | |

**User's choice:** Extender clases existentes; sección Public al final; post_detail completo; hero enhancement editorial.

---

## Claude's Discretion

- Valores exactos max-width error/contact
- Detalle tipográfico hero
- Layout exacto metadatos autor prominente
- Nombres clases utility finales

## Deferred Ideas

- Modal/ilustraciones error pages
- Rediseño layout blog (timeline/grid)
- Dark mode, email templates, hreflang JSON-LD
