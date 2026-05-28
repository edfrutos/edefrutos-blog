# Phase 32: UI Foundation - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-21
**Phase:** 32-UI Foundation
**Areas discussed:** CSS architecture, Jinja macros, Pilot template, Iconography, Density

---

## CSS Architecture

| Option | Description | Selected |
|--------|-------------|----------|
| Monolito app.css | Sección /* Admin */ al final | ✓ |
| Split admin.css | Archivo separado cargado en admin | |
| Prefijo .admin-*/.auth-* | Naming explícito | ✓ |
| Clases genéricas | Sin prefijo | |
| Extender :root tokens | --space-*, --radius-* | ✓ |
| Mantener tokens actuales | Solo clases | |
| Mantener utilidades flex | .flex, .gap-2 existentes | ✓ |

**User's choice:** Monolito + prefijo + tokens extendidos + utilidades flex conservadas

---

## Jinja Macros

| Option | Description | Selected |
|--------|-------------|----------|
| Mínimo | page_header + empty_state | ✓ |
| Moderado/Rico | Más macros form/badge | |
| templates/macros/ui.html | Un archivo | ✓ |
| Import por template | from macros/ui.html import | ✓ |
| page_header title+subtitle+actions | Caller slot acciones | ✓ |

**User's choice:** Scope mínimo, ui.html, import explícito, API page_header completa

---

## Pilot Template

| Option | Description | Selected |
|--------|-------------|----------|
| login.html | Formulario auth representativo | ✓ |
| dashboard.html | Más complejo | |
| Ninguno | Solo CSS/macros | |
| Solo estilos | style= → clases, markup igual | ✓ |
| Polish completo | Adelantar fase 33 | |

**User's choice:** login.html, profundidad styles-only

---

## Iconography

| Option | Description | Selected |
|--------|-------------|----------|
| Texto solo | Sin iconos en botones | ✓ |
| Marcadores CSS | ::before Unicode | |
| SVG inline macro | icon() en ui.html | |
| Empty state | Claude's discretion | ✓ |

**User's choice:** Texto solo; empty state a criterio implementador

---

## Density

| Option | Description | Selected |
|--------|-------------|----------|
| Admin compacto | Tablas densas 16–20px | ✓ |
| .card--compact / .card--flush | Modificadores | ✓ |
| Auth responsive | 420px móvil / 520px desktop | ✓ |

**User's choice:** Compact admin, card modifiers, auth responsive width

---

## Claude's Discretion

- Valores exactos tokens spacing/radius
- Orden sección CSS Admin & Auth
- Login piloto usa macro page_header o solo clases
- Empty state icon box vs texto por contexto

## Deferred Ideas

- Macro form_field — fases posteriores
- Split admin.css — descartado
- SVG icons — descartado v2.0
- A11y completo login — fase 33
