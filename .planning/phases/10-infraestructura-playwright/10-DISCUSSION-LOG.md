# Phase 10: Infraestructura Playwright — Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-20
**Phase:** 10 — Infraestructura Playwright
**Mode:** auto
**Areas discussed:** Organización suite, Stack/browsers, Ciclo de vida app, Prueba smoke, Documentación

---

## Organización de la suite

| Option | Description | Selected |
|--------|-------------|----------|
| `tests/e2e/` + marcador `e2e` | Directorio separado; CI/pytest default excluye browser | ✓ |
| Solo marcador en `tests/integration/` | Menos carpetas; mezcla HTTP y browser | |
| Proyecto Playwright JS aparte | Fuera del stack Python | |

**Auto choice:** `tests/e2e/` + `-m "not e2e"` en addopts por defecto.

---

## Ciclo de vida de la app

| Option | Description | Selected |
|--------|-------------|----------|
| Werkzeug thread + puerto efímero | Mismo proceso que pytest; `create_app('testing')` | ✓ |
| `flask run` en 5003 | Conflicto con dev; manual | |
| Servidor externo / base_url fijo | Frágil en CI | |

**Auto choice:** thread session-scoped con `TestingConfig`.

---

## Browsers

| Option | Description | Selected |
|--------|-------------|----------|
| Chromium only | Alineado con REQUIREMENTS out-of-scope | ✓ |
| Chromium + Firefox | Más CI time | |

**Auto choice:** Chromium only.

---

## Prueba smoke

| Option | Description | Selected |
|--------|-------------|----------|
| Home pública sin login | Mínimo viable TEST-10 | ✓ |
| Login en fase 10 | Scope creep → fase 11 | |

**Auto choice:** smoke home only.

---

## Claude's Discretion

- Versiones exactas playwright/pytest-playwright
- Selectores del smoke tras leer templates
- Detalle fixture `base_url`

## Deferred Ideas

- Flujos login/post/contacto (fase 11)
- CI E2E (fase 12)
