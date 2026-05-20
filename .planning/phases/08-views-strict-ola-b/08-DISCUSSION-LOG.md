# Phase 8: Views strict (Ola B) - Discussion Log

> Audit trail only. Decisions in CONTEXT.md.

**Date:** 2026-05-20  
**Areas:** Orden, Flask-Login, WTForms, Uploads, Decoradores, pyrightconfig

---

## Orden de trabajo

| Option | Selected |
|--------|----------|
| api → main → admin → auth | ✓ |
| auth → admin primero | |
| main+api luego admin+auth | |

## Flask-Login

| Option | Selected |
|--------|----------|
| cast(User, current_user) | ✓ |
| Ampliar stub proxy | |
| helper _current_user() | |

## WTForms

| Option | Selected |
|--------|----------|
| Helpers tras validate | ✓ |
| assert data | |
| TypedForm | |

## Uploads

| Option | Selected |
|--------|----------|
| Mantener BytesIO | ✓ |
| Solo firmas | |
| Helper compartido | |

## Decoradores

| Option | Selected |
|--------|----------|
| cast(F, wrapper) | ✓ |
| ParamSpec | |
| Relajar en config | |

## pyrightconfig

| Option | Selected |
|--------|----------|
| Incremental + quitar bloque views al final | ✓ |
| Big bang | |
