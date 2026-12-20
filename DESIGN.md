---
name: EdeFrutos Blog
description: Blog personal sobrio; contenido Markdown primero, admin como herramienta fiable.
colors:
  primary: "#2f4f6f"
  primary-hover: "#243d57"
  nav-bg: "#1a2332"
  success: "#0d7a5c"
  success-bg: "#e6f4ef"
  success-text: "#065f46"
  warning: "#b45309"
  warning-bg: "#fef3e2"
  warning-text: "#92400e"
  error: "#b42318"
  error-bg: "#fdeeed"
  error-text: "#991b1b"
  info: "#1d4ed8"
  info-bg: "#eef3fc"
  info-text: "#1e40af"
  surface: "#fafbfc"
  page-bg: "#f6f7f9"
  text-primary: "#2c3440"
  text-muted: "#5c6573"
  text-dark: "#1a2332"
  border: "#d8dde5"
  code-bg: "#eef0f3"
  code-block-bg: "#1a2332"
  code-block-text: "#eef0f3"
typography:
  display:
    fontFamily: "-apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "2em"
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "-0.02em"
  headline:
    fontFamily: "-apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "1.3em"
    fontWeight: 600
    lineHeight: 1.35
  title:
    fontFamily: "-apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "1.1em"
    fontWeight: 600
    lineHeight: 1.4
  body:
    fontFamily: "-apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "1em"
    fontWeight: 400
    lineHeight: 1.7
  label:
    fontFamily: "-apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "0.9em"
    fontWeight: 500
    lineHeight: 1.4
rounded:
  sm: "4px"
  md: "8px"
  lg: "12px"
  pill: "20px"
  full: "50%"
spacing:
  xs: "6px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "28px"
  page-gutter: "20px"
  content-max: "900px"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "#ffffff"
    rounded: "{rounded.md}"
    padding: "10px 22px"
  button-primary-hover:
    backgroundColor: "{colors.primary-hover}"
    textColor: "#ffffff"
    rounded: "{rounded.md}"
    padding: "10px 22px"
  button-outline:
    backgroundColor: "transparent"
    textColor: "{colors.primary}"
    rounded: "{rounded.md}"
    padding: "10px 22px"
  card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text-primary}"
    rounded: "{rounded.lg}"
    padding: "28px"
---

# Design System: EdeFrutos Blog

## Overview

**Creative North Star: "The Clear Workshop"**

Taller de escritura técnica: superficies claras, tipografía system-ui legible, acento steel-blue contenido. El blog prioriza Markdown; el admin prioriza densidad útil.

Fuente de verdad visual: `static/css/app.css` (tokens `:root`). Layout: `templates/base.html`.

**Key Characteristics:**

- Nav sólida `--nav-bg` sin gradiente decorativo
- Acento `--primary: #2f4f6f` reservado a CTAs, focus y paginación activa
- System font stack nativo (product register)
- Tokens semánticos completos (bg, border, text por estado)
- Breakpoint nav móvil: 768px con menú colapsable
- WCAG: skip link, landmarks, focus-visible, reduced-motion

## Colors

Paleta Restrained: neutros tintados + acento steel-blue ≤10% en lectura.

### Primary

- **Steel Blue** (`#2f4f6f` / oklch(38% 0.06 250)): Botones primarios, outline, focus ring, paginación activa.

### Neutral

- **Page Mist** (`#f6f7f9`): Fondo body.
- **Surface Paper** (`#fafbfc`): Cards, inputs, modals (no blanco puro).
- **Ink Body** (`#2c3440`): Texto principal.
- **Ink Muted** (`#5c6573`): Metadatos, footer.
- **Ink Strong** (`#1a2332`): Títulos, nav background, code blocks.
- **Hairline** (`#d8dde5`): Bordes.

### Semantic

Pares bg / border / text por estado: success, warning, error, info (ver `app.css`).

### Named Rules

**The Restrained Accent Rule.** El acento no domina pantallas de lectura; en admin aparece en CTAs y focus.

**The Solid Nav Rule.** Nav usa color sólido `--nav-bg`. Prohibido reintroducir gradientes decorativos.

## Typography

**Display / Body / Label:** system-ui stack (`-apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif`).

**Character:** Neutra, fiable, sin personalidad display. Adecuada para CMS product.

### Hierarchy

- **Display** (700, 2em): H1 post.
- **Headline** (600, 1.3em): Títulos listado.
- **Title** (600, 1.1em): H2/H3 Markdown.
- **Body** (400, 1em, 1.7): Párrafos; ~65–75ch en `.page-wrapper`.
- **Label** (500, 0.9em): Form labels, nav, metadatos.

### Named Rules

**The Content Line Rule.** `line-height` ≥ 1.7 en lectura.

## Elevation

Flat-by-default con sombras suaves en hover.

### Shadow Vocabulary

- **Card rest** (`var(--shadow-sm)`): Cards en reposo.
- **Card hover** (`var(--shadow-md)`): Elevación interactiva.
- **Dropdown** (`var(--shadow-dropdown)`): Menú perfil.
- **Focus ring** (`0 0 0 3px var(--primary-focus)`): Inputs y controles.

### Named Rules

**The Flat-By-Default Rule.** Sombras indican interactividad, no decoración.

## Components

### Buttons

- Min-height 44px; `:focus-visible` outline 2px.
- Primary: `--primary` / hover `--primary-hover`.
- Disabled: opacity 0.55, sin transform.

### Flash Messages

- Borde semántico completo 1px (no side-stripe).
- Texto vía `--*-text` tokens.

### Navigation

- Sticky 60px, sólida `--nav-bg`.
- Móvil: botón Menú + panel colapsable.
- Badge pendientes con `aria-label` descriptivo.

### Profile Menu

- `<button>` con ARIA menu; teclado ArrowUp/Down/Escape/Tab.

### Logo

Plumilla de acero y latón que escribe, con la almohadilla de Markdown calada: escribir en Markdown
y publicar. Es la única pieza con acabado realista; el resto de la interfaz sigue siendo plana.

- `static/images/logo.svg`: desde 32 px (cabecera, documentación). Original de los PNG y de `og-default.jpg`.
- `static/images/favicon.svg` y `favicon.ico`: versión simplificada, sin almohadilla, para 16–48 px.
- Sin texto incrustado: el nombre del blog es editable y va siempre como texto al lado.

## Do's and Don'ts

### Do

- **Do** mantener tokens en `static/css/app.css` como única fuente de color.
- **Do** usar `:focus-visible` en todos los controles interactivos.
- **Do** respetar `prefers-reduced-motion`.
- **Do** cachear CSS vía archivo estático en producción.

### Don't

- **Don't** reintroducir gradientes púrpura/azul decorativos (anti-referencia SaaS).
- **Don't** usar `border-left` > 1px como acento de color en alertas.
- **Don't** usar `innerHTML` para contenido dinámico en modals.
- **Don't** usar `#fff` / `#000` en superficies grandes.
- **Don't** animar propiedades de layout.
