# Phase 38: Admin Export - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-29
**Phase:** 38-admin-export
**Areas discussed:** Header y stats, Opciones radio, Loading/progress, JS inline, Instrucciones y empty state

---

## Header y stats

| Option | Description | Selected |
|--------|-------------|----------|
| Reutilizar page_header + admin-stats (3 cards) | Coherente con dashboard fase 35 | ✓ |
| Grid custom export-stats | Mismo look, CSS separado | |
| Sin fila de stats | Solo formulario | |

| Option | Description | Selected |
|--------|-------------|----------|
| «Volver al panel» → admin.dashboard | Patrón fases 35–37, sin ← | ✓ |
| «Volver a posts» | Mismo destino, copy distinto | |

**User's choice:** page_header + admin-stats reuse; Volver al panel

---

## Opciones radio

| Option | Description | Selected |
|--------|-------------|----------|
| Cards radio (.export-option) | Borde + highlight con clase CSS | ✓ |
| Adaptar form-check-list | Patrón fase 37 para radios | |
| Radios nativos simples | Mínimo visual | |

| Option | Description | Selected |
|--------|-------------|----------|
| JS añade .export-option--selected | Sin style= en JS | ✓ |
| Solo CSS :has(input:checked) | Sin JS para highlight | |

**User's choice:** export-option cards + JS class toggle

---

## Loading/progress

| Option | Description | Selected |
|--------|-------------|----------|
| Botón disabled + «Generando…» + aria-busy | Feedback en submit | ✓ |
| Overlay sobre formulario | Panel progreso completo | |
| Solo aria-live | Sin cambio visual botón | |

| Option | Description | Selected |
|--------|-------------|----------|
| Reset tras 30s timeout | Si descarga falla silenciosamente | ✓ |
| Sin reset automático | Usuario recarga manualmente | |

**User's choice:** button spinner + 30s timeout reset

---

## JS inline

| Option | Description | Selected |
|--------|-------------|----------|
| static/js/admin-export.js | ROADMAP criterio 4 | ✓ |
| Añadir a app.js | Condicional por página | |
| Inline mínimo | <10 líneas | |

**User's choice:** archivo externo admin-export.js

---

## Instrucciones y empty state

| Option | Description | Selected |
|--------|-------------|----------|
| <details> nativo estilizado | Sin emoji ⚠️ | ✓ |
| Card collapsible custom | Más JS | |

| Option | Description | Selected |
|--------|-------------|----------|
| Banner .admin-export-warning si total==0 | Botón disabled, contexto export | ✓ |
| empty_state macro | CTA crear post | |
| empty_state + ocultar form | Ambos | |

**User's choice:** details nativo + warning banner

---

## Claude's Discretion

- Copy exacto hints y subtitle
- Nombres clases auxiliares export-preview, export-option__hint
- Tests count and names

## Deferred Ideas

None
