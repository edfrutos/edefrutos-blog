# Phase 7: Utils strict (Ola A) - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md.

**Date:** 2026-05-20
**Phase:** 7-Utils strict (Ola A)
**Areas discussed:** Orden de trabajo, Estrategia wxr, Transición pyrightconfig, Política type: ignore, mail.py hilo daemon

---

## Orden de trabajo

| Option | Description | Selected |
|--------|-------------|----------|
| Rollout documentado | rate_limit + markdown → mail → wxr | ✓ |
| Pesados primero | mail → wxr → pequeños | |
| Un solo plan | Todos en mismo wave | |

**User's choice:** Rollout documentado (quick wins primero)

---

## Estrategia wxr.py

| Option | Description | Selected |
|--------|-------------|----------|
| API pública estricta | list[Post], casts ElementTree internos | ✓ |
| TypedDict nodos WXR | Más trabajo, más claridad | |
| Mínimo | Solo firmas exportadas | |

**User's choice:** API pública estricta

---

## Transición pyrightconfig

| Option | Description | Selected |
|--------|-------------|----------|
| Incremental por archivo | strict[] + quitar bloque utils al final | ✓ |
| Big bang | Todo de una vez | |
| Híbrido | Pequeños día 1, pesados al final con bloque | |

**User's choice:** Incremental por archivo

---

## Política type: ignore

| Option | Description | Selected |
|--------|-------------|----------|
| Cero tolerancia | Sin ignores nuevos | |
| Documentados | Comentario obligatorio por qué/cuándo quitar | ✓ |
| Solo wxr interno | Máx. 3 en ElementTree | |

**User's choice:** Ignores documentados puntuales

---

## mail.py — hilo daemon

| Option | Description | Selected |
|--------|-------------|----------|
| Tipar app como Flask | _get_current_object(), worker explícito | ✓ |
| Cast en límite | Sin refactor | |
| Helper run_in_app_context | Extraer utilidad | |

**User's choice:** Tipar app como Flask

---

## Claude's Discretion

- Stubs adicionales, commits atómicos por archivo, skips si archivo ya strict-clean

## Deferred Ideas

- Helper run_in_app_context, TypedDict WXR exhaustivo, views strict (fase 8), config global (fase 9)
