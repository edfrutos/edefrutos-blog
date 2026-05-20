# Feature Landscape: Blog Features (Imágenes Destacadas y Contacto)

**Domain:** Blog personal con CMS Flask
**Researched:** 2026-05-20

## Table Stakes

Features que los usuarios esperan. Si faltan, el producto se siente incompleto y los usuarios se van.

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| **Featured image en listado de posts** | Los usuarios esperan ver imágenes en listas de blogs desde 2010+. Un listado sin imágenes se siente anticuado y poco profesional. | Low | Extraer primera imagen del Markdown (regex simple). El blog ya tiene imágenes en posts. |
| **Imagen optimizada para rendimiento** | Core Web Vitals afecta SEO. Imágenes grandes causan abandono (>3s load = pérdida de visitantes). | Medium | Comprimir a <200KB, formato WebP/AVIF, dimensiones específicas (1200x628px). Requiere pipeline de optimización. |
| **Contacto visible y fácil de encontrar** | 38% de usuarios que empiezan a llenar formularios de contacto los abandonan si es difícil encontrarlos o usar. | Low | Enlace en navegación principal, página dedicada `/contact`. Ya existe infraestructura Flask-Mail. |
| **Formulario minimalista (3-4 campos)** | Cada campo adicional reduce conversión 5-10%. Formularios largos tienen tasas de completado <10%. | Low | Nombre, Email, Mensaje (+ honeypot oculto). Ya hay validación manual en Flask. |
| **Protección anti-spam sin fricción** | Los usuarios odian CAPTCHA. 62% del spam en 2026 es texto fluido generado por IA, CAPTCHA no funciona y reduce conversión 30-40%. | Low | Honeypot + rate limiting (3/hora por IP). No requiere librerías externas. |

## Differentiators

Features que destacan el producto. No esperados, pero valorados y pueden dar ventaja competitiva.

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **Auto-generación de OG images** | Compartir en redes sociales con preview profesional aumenta clicks 30-50%. Auto-generación elimina trabajo manual. | High | Generar imagen 1200x630px con título/fecha/categoría usando Pillow o Playwright. Patrón dominante en 2026 (Next.js Satori, Astro Resvg). |
| **Respuesta automática con tiempo estimado** | Reducir ansiedad del usuario ("¿Cuándo responderán?"). Aumenta confianza y reduce mensajes de seguimiento. | Low | Email automático tras envío: "Gracias, respondo en 24-48h". Usa Flask-Mail existente. |
| **Lazy loading de imágenes** | Mejora rendimiento percibido. LCP (Largest Contentful Paint) es métrica crítica de Core Web Vitals. | Low | `loading="lazy"` en imágenes no-above-the-fold. Primera imagen eager, resto lazy. |

## Anti-Features

Features que deliberadamente NO construir.

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| **CAPTCHA (reCAPTCHA, hCaptcha)** | Reduce conversión 30-40%, frustra usuarios móviles, crea barreras de accesibilidad, y spammers sofisticados lo resuelven con servicios ($0.001/solve). | Honeypot + rate limiting + scoring pasivo de comportamiento. |
| **Imágenes destacadas como campo separado en admin** | Requiere cambio de schema, duplica trabajo (subir imagen + elegir destacada). Más complejo de mantener. | Extraer primera imagen del contenido Markdown automáticamente. |

## MVP Recommendation

Priorizar en orden:

### Fase 1: Table Stakes (must-have antes de lanzar mejoras)
1. **Featured image en listado** — Extraer primera imagen del Markdown, mostrar en `/blog` con layout left-image + right-text
2. **Optimización básica de imágenes** — Comprimir a <200KB, redimensionar a 1200x628px
3. **Formulario de contacto minimalista** — 3 campos (Nombre, Email, Mensaje), visible en navegación
4. **Protección anti-spam básica** — Honeypot + rate limiting 3/hora

### Fase 2: Diferenciadores (ventaja competitiva)
5. **Lazy loading de imágenes** — Primera eager, resto lazy
6. **Respuesta automática** — Email "Respondo en 24-48h"

### Diferir (no MVP)
- **OG image auto-generation** — Alto valor, pero alta complejidad. Diferir a siguiente milestone.

## Sources

**Featured Images:**
- Melotools: Best Image Sizes for Blogs in 2026 — HIGH confidence
- ShinyAz: Auto-Generating Dynamic OG Images — HIGH confidence

**Contact Forms:**
- Verlua: Contact Form Optimization 2026 — HIGH confidence
- OrbitForms: Contact Form Best Practices — MEDIUM confidence

---
*Feature research for: Flask Blog CMS*
*Researched: 2026-05-20*
