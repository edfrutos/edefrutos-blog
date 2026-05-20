---
phase: 2
slug: ux-features
status: draft
shadcn_initialized: false
preset: none
created: 2026-05-20
---

# Phase 2 — UI Design Contract

> Contrato visual e interactivo para imágenes destacadas en listado y formulario de contacto. Generado por gsd-ui-researcher, verificado por gsd-ui-checker.

---

## Design System

| Property | Value |
|----------|-------|
| Tool | none |
| Preset | not applicable (Flask + Jinja2, CSS inline en `base.html`) |
| Component library | none — clases existentes: `.card`, `.btn`, `.form-group`, `.flash`, utilidades `.flex` |
| Icon library | Emoji inline (patrón existente: 📝 en empty state) + SVG inline opcional para placeholder |
| Font | Inter, Segoe UI, Tahoma, Geneva, Verdana, sans-serif |

**shadcn gate:** No aplica — proyecto server-rendered sin React/Tailwind. Extender únicamente `templates/base.html` y plantillas hijas.

**Fuentes de verdad CSS:** `templates/base.html` líneas 8–375 (`:root`, componentes, utilidades, responsive `@media (max-width: 640px)`).

---

## Spacing Scale

Valores declarados (múltiplos de 4 salvo excepciones documentadas):

| Token | Value | Usage |
|-------|-------|-------|
| xs | 4px | Margen interno badges, espaciado inline navbar |
| sm | 8px | `.gap-2`, `.mt-1`, gap entre badges en card |
| md | 16px | `.mb-2`, `.mt-2`, padding flash vertical, gap móvil entre secciones |
| lg | 24px | `.mt-3`, padding footer, margen inferior metadata en card |
| xl | 32px | Gap desktop entre imagen y texto en `.post-card-content` (preferir 32px sobre 20px de RESEARCH para alinear escala) |
| 2xl | 48px | Padding vertical empty state contacto (si aplica) |
| 3xl | 64px | No usar en esta fase |

**Excepciones (mantener coherencia con código existente):**

| Valor | Uso | Razón |
|-------|-----|-------|
| 20px | Margen inferior entre cards en listado (`margin-bottom: 20px`) | Patrón actual en `blog.html` — no refactorizar en esta fase |
| 28px | Padding interno `.card` | Valor establecido en `base.html` |
| 30px | `.page-wrapper` margin-top | Layout global existente |
| 44px min | Área táctil botones `.btn` (padding 10px×22px + línea ~14px) | WCAG target size — ya cumplido por `.btn` |

---

## Typography

Base del documento: 16px (`1em`). Máximo 2 pesos en nuevos estilos: **400** (regular) y **600** (semibold). Pesos 500/700 existentes en navbar y brand — no introducir pesos nuevos.

| Role | Size | Weight | Line Height |
|------|------|--------|-------------|
| Body | 16px (0.95em–1em) | 400 | 1.5 (body global 1.7 — no reducir en párrafos largos) |
| Label | 14px (0.9em) | 500 | 1.4 |
| Heading | 20px (1.25em card title) / 29px (1.8em page h1) | 600 | 1.2 |
| Display | 28px (1.75em redondeado desde 1.8em) | 600 | 1.2 |

**Jerarquía por superficie:**

| Elemento | Especificación |
|----------|----------------|
| H1 página (`Artículos`, `Contacto`) | 28px, weight 600, color `var(--dark)` |
| H2 título post en card | 20px, weight 600, color `var(--dark)` |
| Resumen / metadatos | 14px, color `var(--text-light)` via `.text-muted` |
| Labels formulario | 14px, weight 500, color `var(--dark)` — reutilizar `label` en `base.html` |
| Inputs / textarea | 15px → normalizar a **16px** en `contact.html` si se añade clase; por defecto 0.95em (~15px) aceptable |
| Botones | 14px (0.9em), weight 500 |
| Flash messages | 15px (0.95em) |

---

## Color

| Role | Value | Usage |
|------|-------|-------|
| Dominant (60%) | `#f8fafc` (`--light`) | `body` background, áreas vacías |
| Secondary (30%) | `#ffffff` + `#e5e7eb` (`--border`) | Cards `.card`, inputs, placeholder surface |
| Accent (10%) | `#667eea` (`--primary`) | Ver lista reservada abajo |
| Destructive | `#ef4444` (`--error`) | Solo acciones destructivas (no hay en esta fase) |

**Tokens semánticos (reutilizar, no redefinir):**

| Token | Hex | Uso fase 2 |
|-------|-----|------------|
| `--success` | `#10b981` | Flash success, borde izquierdo |
| `--error` | `#ef4444` | Errores de campo, flash error |
| `--text` | `#374151` | Texto principal |
| `--text-light` | `#6b7280` | Metadatos, hints |
| `--dark` | `#1f2937` | Títulos |

**Accent reservado para (no expandir):**

- Botón primario submit contacto (`.btn-primary`)
- Estado focus en inputs (`border-color: var(--primary)` + box-shadow existente)
- Paginación `.current` y hover (ya definido)
- Enlace activo navbar cuando ruta es `/contacto` (clase `.active` en nav)
- Badge "Destacado" mantiene `--warning` — no cambiar a primary

**Navbar:** Mantener gradiente `#1e3c72` → `#2a5298` — no es parte del ratio 60/30/10 de contenido; enlace "Contacto" usa mismos estilos que "Inicio".

---

## Copywriting Contract

| Element | Copy |
|---------|------|
| Primary CTA (contacto) | **Enviar mensaje** |
| Secondary CTA (blog card) | **Leer →** (mantener existente) |
| Navbar link | **Contacto** |
| Empty state heading (blog sin posts) | **Aún no hay artículos** (sin cambio) |
| Empty state body (blog) | Admin: «Crea el primer post desde el panel de administración.» / Visitante: «Vuelve pronto.» |
| Success flash (contacto POST OK) | **Tu mensaje ha sido enviado. Te responderemos pronto.** |
| Success flash (honeypot silencioso) | Mismo mensaje success — no revelar detección de bot |
| Error state (validación formulario) | Por campo: mensajes WTForms en español (ej. «El email es obligatorio», «Email inválido»). Global si `validate_on_submit` falla sin campo: **Revisa los campos marcados e inténtalo de nuevo.** |
| Rate limit (HTTP 429) | **Has enviado demasiados mensajes. Inténtalo de nuevo en una hora.** |
| Error genérico envío email (log only; usuario) | **No hemos podido enviar tu mensaje. Inténtalo más tarde.** (flash `error` — solo si implementación expone fallo; por defecto success optimista tras encolar thread) |
| Destructive confirmation | N/A — sin acciones destructivas en esta fase |

**Labels de formulario (español, sentence case):**

| Campo | Label | Placeholder (opcional) |
|-------|-------|------------------------|
| name | Nombre | Tu nombre |
| email | Email | tu@email.com |
| subject | Asunto | ¿En qué podemos ayudarte? |
| message | Mensaje | Escribe tu mensaje aquí… |
| website (honeypot) | Website | (vacío, oculto) |

**Atributos HTML5 `required`:** nombre, email, asunto, mensaje.

**Página contacto:**

| Elemento | Copy |
|----------|------|
| Título H1 | **Contacto** |
| Intro bajo H1 | **¿Tienes alguna pregunta o sugerencia? Escríbenos y te responderemos lo antes posible.** |

---

## Registry Safety

| Registry | Blocks Used | Safety Gate |
|----------|-------------|-------------|
| shadcn official | none | not required |
| Third-party | none | not required |

---

## Phase Components

### 1. Post card con imagen destacada (`blog.html`)

**Estructura desktop (≥641px):**

```
┌─────────────────────────────────────────────────────────┐
│ card (padding 28px)                                      │
│ ┌──────────────┬──────────────────────────────────────┐ │
│ │ imagen 40%   │ metadata + tags + título + resumen   │ │
│ │              │ autor + CTA "Leer →"                  │ │
│ └──────────────┴──────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

**CSS nuevo (añadir en `base.html` o bloque `{% block extra_styles %}` en blog):**

```css
.post-card-content {
    display: flex;
    gap: 32px;
    align-items: flex-start;
}
.post-featured-image {
    flex: 0 0 40%;
    max-width: 40%;
    max-height: 300px;
    width: 100%;
    object-fit: cover;
    border-radius: 8px;
    background: #f3f4f6;
}
.post-card-text {
    flex: 1;
    min-width: 0;
}
.post-card-placeholder {
    flex: 0 0 40%;
    max-width: 40%;
    aspect-ratio: 16 / 9;
    max-height: 300px;
    background: #f3f4f6;
    border: 1px dashed var(--border);
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--text-light);
    font-size: 14px;
}
```

**Móvil (≤640px):** `flex-direction: column`; imagen/placeholder `width: 100%`, `max-width: 100%`, `max-height: 200px`, `flex: 0 0 auto`.

**Imagen con URL:**

- `<img src="{{ post.featured_image_url }}" alt="{{ post.title }}" class="post-featured-image" loading="lazy" width="400" height="300">`
- `loading="lazy"` en todas las imágenes del listado (below-the-fold)
- `object-fit: cover` obligatorio
- Sin lazy en primera card above-fold si Lighthouse LCP empeora — criterio: solo cards desde la 2ª en adelante pueden omitir lazy en card 1; **default: lazy en todas** del listado paginado

**Sin imagen (IMG-05):**

- Mostrar `.post-card-placeholder` con texto **Sin imagen** y emoji 🖼️ (centrado)
- Mantener layout 40/60 en desktop para alineación visual entre cards con y sin imagen

**Orden DOM móvil:** imagen/placeholder arriba, texto abajo (natural con `column`).

### 2. Enlace navbar «Contacto» (`base.html`)

- Insertar `<li><a href="{{ url_for('main.contact') }}">Contacto</a></li>` **inmediatamente después** de `<li>Inicio</li>` y **antes** del bloque `{% if current_user.is_authenticated %}`.
- Clase `.active` cuando `request.endpoint == 'main.contact'`.
- Mismos estilos que enlace «Inicio» (sin `btn-nav`).

### 3. Página contacto (`contact.html` nuevo)

**Layout:**

- Extends `base.html`
- Contenido dentro de `.page-wrapper` existente
- Un `.card` contenedor del formulario (max-width heredado 900px del wrapper)
- H1 + párrafo intro + form

**Formulario:**

- Método POST, clase contenedora opcional `.contact-form`
- Campos en orden: Nombre → Email → Asunto → Mensaje
- Errores de campo: `<span class="text-error">` debajo del input — **añadir estilo:**

```css
.text-error {
    display: block;
    color: var(--error);
    font-size: 14px;
    margin-top: 4px;
}
```

- Honeypot: `<div style="display:none;" aria-hidden="true">` con `tabindex="-1"` y `autocomplete="off"` en input `website`
- Submit: `<button type="submit" class="btn btn-primary">Enviar mensaje</button>`
- Textarea mensaje: `min-height: 120px` (existente), `rows="6"`, validación 10–5000 caracteres (backend)

**Estados visuales:**

| Estado | Presentación |
|--------|----------------|
| Default | Form vacío o repoblado tras error |
| Field error | Borde input `var(--error)`, mensaje `.text-error` debajo |
| Success | Flash success en `.flash-container` (global), usuario permanece en `/contacto` |
| Rate limited | Página 429 mínima o template error con copy definido — fondo `--light`, card centrada |

### 4. Flash messages (sin cambio estructural)

Reutilizar `.flash.success` / `.flash.error` existentes. Categoría `success` tras envío contacto.

---

## Interaction & Accessibility

| Requisito | Especificación |
|-----------|----------------|
| Focus visible | Reutilizar `box-shadow` focus en inputs — no eliminar |
| Honeypot | `aria-hidden="true"` en contenedor; no anunciar a lectores de pantalla |
| Imagen decorativa placeholder | `role="img"` + `aria-label="Sin imagen destacada"` o texto visible «Sin imagen» |
| Imagen post | `alt="{{ post.title }}"` descriptivo |
| Contraste flash success/error | Mantener pares existentes (#065f46 sobre #d1fae5, etc.) |
| Teclado | Tab order: campos visibles → submit; honeypot fuera de tab (`tabindex="-1"`) |
| Touch targets | Botón submit `.btn` — mínimo 44×44px área clicable |

---

## Responsive Breakpoints

| Breakpoint | Comportamiento |
|------------|----------------|
| `> 640px` | Post card horizontal 40/60; nav padding 40px |
| `≤ 640px` | Post card vertical; `.card` padding 18px; nav padding 16px |

Alinear con `@media (max-width: 640px)` existente en `base.html` — **no introducir breakpoint nuevo**.

---

## Traceability (Requirements → UI)

| ID | UI deliverable |
|----|----------------|
| IMG-02 | `.post-featured-image` visible en card |
| IMG-03 | Flex 40/60 desktop, column móvil |
| IMG-04 | `loading="lazy"`, dimensiones width/height, optimización backend (<200KB) |
| IMG-05 | `.post-card-placeholder` con copy «Sin imagen» |
| CONT-01 | 4 campos + labels español |
| CONT-02 | `type="email"` + `.text-error` en validación |
| CONT-03 | `{{ form.csrf_token }}` — sin cambio visual |
| CONT-04 | Honeypot oculto — sin UI visible |
| CONT-05 | Nav «Contacto» |
| CONT-06 | Flash success copy definido |

---

## Claude's Discretion (resolved)

| Área | Decisión UI |
|------|-------------|
| Placeholder | Bloque 40% con `aspect-ratio: 16/9`, fondo `#f3f4f6`, borde dashed, texto «Sin imagen» + 🖼️ |
| Flash confirmación | «Tu mensaje ha sido enviado. Te responderemos pronto.» |
| Límite mensaje | Textarea min-height 120px; hint opcional bajo campo: «Mínimo 10 caracteres» en `var(--text-light)` 14px |
| Rate limit UI | Mensaje flash o página 429 con copy definido; sin countdown timer |

---

## Checker Sign-Off

- [ ] Dimension 1 Copywriting: PASS
- [ ] Dimension 2 Visuals: PASS
- [ ] Dimension 3 Color: PASS
- [ ] Dimension 4 Typography: PASS
- [ ] Dimension 5 Spacing: PASS
- [ ] Dimension 6 Registry Safety: PASS

**Approval:** pending

---

*Phase: 02-ux-features*
*UI contract: 2026-05-20*
*Sources: 02-CONTEXT.md (12 decisions), 02-RESEARCH.md (patterns), templates/base.html, templates/blog.html, REQUIREMENTS.md IMG/CONT*
