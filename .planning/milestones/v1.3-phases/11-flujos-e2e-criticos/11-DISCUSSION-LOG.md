# Phase 11: Flujos E2E críticos — Discussion Log

> **Audit trail only.** Decisions are captured in CONTEXT.md.

**Date:** 2026-05-20
**Areas discussed:** CSRF en e2e, Login UI, EasyMDE/post, Contacto+mock mail, Organización archivos

---

## CSRF en suite E2E

| Option | Description | Selected |
|--------|-------------|----------|
| CSRF on en toda `e2e_app` | Paridad con integración y producción | ✓ |
| CSRF off (solo fase 10) | Contacto no probado con token real | |

**Auto choice:** Activar `WTF_CSRF_ENABLED=True` en fixture `e2e_app`.

---

## Verificación de post publicado

| Option | Description | Selected |
|--------|-------------|----------|
| Listado público `/blog` | Usuario ve el artículo | ✓ |
| Solo panel admin | Más débil | |

**Auto choice:** Aserción en `/blog` con título único.

---

## EasyMDE contenido

| Option | Description | Selected |
|--------|-------------|----------|
| `.CodeMirror textarea` + fallback `#content` | Pragmático para Playwright | ✓ |
| Solo API JS `easyMDE.value()` | No expuesto en window | |

---

## Email en contacto

| Option | Description | Selected |
|--------|-------------|----------|
| monkeypatch `enqueue_message` | Igual que TEST-08 | ✓ |
| Solo flash UI | Menos cobertura | |

---

## Organización

| Option | Description | Selected |
|--------|-------------|----------|
| 3 archivos por flujo | Claridad y mantenimiento | ✓ |
| Un solo archivo largo | Menos navegación | |

---

## Claude's Discretion

- Fixture `logged_in_page`
- Timeouts EasyMDE CDN

## Deferred Ideas

- storage_state, CI fase 12, upload imagen E2E
