# Phase 18: Upload dual-format - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-21
**Phase:** 18-upload-dual-format
**Areas discussed:** Contrato helper URL, Política de fallos, Orden de escritura, Límite de alcance

---

## Contrato del helper URL companion

| Option | Description | Selected |
|--------|-------------|----------|
| Ruta relativa static | `uploads/abc.jpg` | ✓ |
| URL completa | Parsear http://... | |
| Ruta absoluta disco | UPLOAD_FOLDER + file | |
| url_for salida | URL pública static | ✓ |
| Solo ruta relativa salida | Sin url_for | |
| image_helpers.py | Misma capa pipeline | ✓ |
| utils/media_urls.py | Módulo nuevo | |
| Privado en admin.py | Solo upload route | |
| None si falta webp | Fase 19 solo img JPEG | ✓ |
| Devolver URL JPEG | Duplicar fallback | |

**User's choice:** Entrada relativa `uploads/*.jpg`; salida `url_for` o `None`; helper en `image_helpers.py`.

---

## Política de fallos y presupuesto

| Option | Description | Selected |
|--------|-------------|----------|
| Mantener solo JPEG | 200 + URL JPEG si WebP falla | ✓ |
| Rollback atómico | Borrar jpg y error | |
| Guardar con warning | Paridad JPEG actual over-budget | ✓ |
| Skip webp over-budget | Solo JPEG | |
| 400 en optimize fail | Sin cambio | ✓ |
| logger.warning | Visibilidad degradación | ✓ |

**User's choice:** Graceful degradation; guardar ambos con warning si over-budget; 400 en fallo de optimización; warnings en logs.

---

## Orden y atomicidad de escritura

| Option | Description | Selected |
|--------|-------------|----------|
| JPEG primero | EasyMDE depende de jpg | ✓ |
| {uuid}.jpg + {uuid}.webp | Mismo hex | ✓ |
| makedirs una vez | Antes del par | ✓ |
| optimize_image_variants_for_upload | Una llamada dual | ✓ |

**User's choice:** Secuencia jpg→webp; naming UUID par; variants API.

---

## Límite de alcance

| Option | Description | Selected |
|--------|-------------|----------|
| Solo EasyMDE upload | admin upload-image | ✓ |
| Helper solo uploads/ | No avatars | ✓ |
| Mock/tmp FS tests | Roadmap integración | ✓ |
| Defer batch histórico | Solo uploads nuevos | ✓ |

**User's choice:** Alcance mínimo roadmap; tests mock filesystem; sin batch.

---

## Claude's Discretion

- Claves exactas de logging over-budget por formato.
- Factorización `_write_upload_pair` vs inline.

## Deferred Ideas

- Avatar dual-format
- Batch re-proceso histórico
- `<picture>` fase 19
