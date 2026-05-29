# Phase 36: Admin Post Form - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-28
**Phase:** 36-admin-post-form
**Areas discussed:** CSS EasyMDE, Modal imagen, Iconos toolbar, Copy del form

---

## CSS EasyMDE y bloque `<style>`

| Option | Description | Selected |
|--------|-------------|----------|
| Mover todo a app.css | Sección Post Form + EasyMDE (recomendado) | ✓ |
| Split post_form.css | Layout en app.css, EasyMDE en archivo separado | |
| Mantener `<style>` | Solo quitar style= inline del markup | |

| Option | Description | Selected |
|--------|-------------|----------|
| page_header macro | Como profile/dashboard | |
| Header simple | Clases admin-page-header sin macro | |
| Claude decide | En planificación/UI-SPEC | ✓ |

**User's choice:** Todo CSS a app.css; header a discreción Claude.

---

## Modal posición de imagen

| Option | Description | Selected |
|--------|-------------|----------|
| HTML estático + .is-open | Sin crear DOM en JS (recomendado) | ✓ |
| JS con clases CSS | Crear modal en JS pero sin inline styles | |
| Claude decide | | |

| Option | Description | Selected |
|--------|-------------|----------|
| Solo texto sin emojis | Sin clase, Centrada, Izquierda… | |
| Texto + descripción | Como ahora sin emojis | |
| Claude decide copy | UI-SPEC define strings | ✓ |

**User's choice:** Modal estático en template; copy a discreción Claude (sin emojis).

---

## Iconos toolbar (Font Awesome)

| Option | Description | Selected |
|--------|-------------|----------|
| Mantener FA CDN | EasyMDE usa fa-upload, fa-image | |
| Quitar FA | Botones custom con texto | |
| Claude decide | Priorizar upload intacto | ✓ |

| Option | Description | Selected |
|--------|-------------|----------|
| Quitar fallback emoji | Confiar en FA o texto abreviado | |
| Fallback texto | Subir / URL si FA falla | |
| Claude decide | | ✓ |

**User's choice:** Font Awesome y fallbacks a discreción Claude.

---

## Botones y ayuda img-help

| Option | Description | Selected |
|--------|-------------|----------|
| Solo texto | Guardar borrador / Publicar sin 💾🚀 | |
| Iconos CSS | Pseudo-elementos decorativos | |
| Claude decide | | ✓ |

| Option | Description | Selected |
|--------|-------------|----------|
| Reescribir img-help | Solo texto, sin 📤🖼 | |
| Colapsar en details | Reducir ruido visual | |
| Claude decide | Estructura y copy | ✓ |

**User's choice:** Botones y img-help a discreción Claude (patrón sin emoji).

---

## Claude's Discretion

- page_header vs header manual
- Modal option labels
- Font Awesome strategy y fallbacks
- Action button copy
- img-help estructura

## Deferred Ideas

None.
