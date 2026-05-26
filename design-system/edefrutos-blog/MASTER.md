# Design System: EdeFrutos Blog (UI Pro Max + DESIGN.md)

**Generated:** 2026-05-26 via ui-ux-pro-max  
**Override:** Tokens visuales de `DESIGN.md` / `static/css/app.css` prevalecen sobre sugerencias genéricas del buscador (no Caveat, no pink CTA).

## UI Pro pattern aplicado

| Fuente | Elección |
|--------|----------|
| Patrón | Newsletter / Content First — lectura y archivo primero |
| Estilo | Swiss Modernism 2.0 — grid sobrio, jerarquía clara, sin decoración |
| Registro público | **Brand** editorial (listado, post, home) |
| Registro admin/auth | **Product** — densidad útil, mismos tokens |

## Tokens (fuente de verdad: `static/css/app.css`)

| Rol | Valor |
|-----|--------|
| Primary | `#2f4f6f` |
| Nav | `#1a2332` sólido, sin gradiente |
| Page bg | `#f6f7f9` |
| Surface | `#fafbfc` |
| Text | `#2c3440` / muted `#5c6573` |

## Tipografía

- System UI stack (sin webfonts externas — rendimiento y confianza técnica).
- Body `line-height: 1.7`; prose post `1.8`; max ~70ch en lectura.

## UI Pro checklist (proyecto)

- [x] Sin emojis como iconos en nav y blog público → SVG / texto
- [x] `cursor: pointer` en enlaces y controles clicables
- [x] Hover sin layout shift (sin `translateY` en botones)
- [x] Flash con borde semántico 1px (no side-stripe)
- [x] `:focus-visible` en controles
- [x] `prefers-reduced-motion`

## Anti-patrones (PRODUCT.md)

No SaaS purple gradient, no hero metrics, no glassmorphism, no startup template.
