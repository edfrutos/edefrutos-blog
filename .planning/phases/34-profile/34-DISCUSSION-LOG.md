# Phase 34: Profile - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-28
**Phase:** 34-profile
**Areas discussed:** Estructura de página, Avatar upload UX, Sección cambio de contraseña, Acciones y confirmaciones

---

## Estructura de página

| Option | Description | Selected |
|--------|-------------|----------|
| Sidebar avatar + formulario 2 cols | Desktop 2 columnas, apilado móvil | ✓ |
| Una columna apilada | Stack en todos los breakpoints | |

**User's choice:** Sidebar avatar + formulario 2 cols

| Option | Description | Selected |
|--------|-------------|----------|
| Macro page_header | Título "Mi perfil" + botón Volver | ✓ |
| Solo h1 admin-page-header__title | Sin macro | |

**User's choice:** Macro page_header

---

## Avatar upload UX

| Option | Description | Selected |
|--------|-------------|----------|
| UX completa | Click + drag-drop + preview + zona drop | ✓ |
| Solo click en avatar | Sin zona drop separada | |

**User's choice:** UX completa

| Option | Description | Selected |
|--------|-------------|----------|
| Overlay texto "Cambiar foto" | Sin emoji 📷 | ✓ |
| Sin overlay hover | Solo zona drop | |

**User's choice:** Overlay texto sin emoji

---

## Sección cambio de contraseña

| Option | Description | Selected |
|--------|-------------|----------|
| Patrón fase 33 | .password-field + Mostrar/Ocultar | ✓ |
| Campos simples | Sin toggle | |

**User's choice:** Patrón fase 33

---

## Acciones y confirmaciones

| Option | Description | Selected |
|--------|-------------|----------|
| confirm() navegador | Sin cambios backend | ✓ |
| Eliminar directo | Sin confirmación | |

**User's choice:** confirm() navegador

| Option | Description | Selected |
|--------|-------------|----------|
| Texto limpio sin emojis | Guardar cambios, Cancelar, Eliminar foto | ✓ |
| Mantener 💾 en Guardar | Solo emoji en submit | |

**User's choice:** Texto limpio sin emojis

---

*Phase: 34-profile*
