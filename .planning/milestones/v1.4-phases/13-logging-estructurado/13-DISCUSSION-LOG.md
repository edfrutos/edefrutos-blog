# Phase 13: Logging estructurado - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-21
**Phase:** 13-logging-estructurado
**Areas discussed:** API de logging, Prod vs dev, request_id, Alcance del cambio

---

## API de logging unificada

| Option | Description | Selected |
|--------|-------------|----------|
| structlog.get_logger(__name__) por módulo | Patrón estándar structlog; alinea con logging_config | ✓ |
| Helper centralizado get_logger() | Wrapper tipado en logging_config | |
| Seguir con current_app.logger | Menos diffs, logs menos estructurados | |

**User's choice:** "el que tú quieras" → Claude seleccionó structlog por módulo (recomendado).

---

## Prod vs dev

| Option | Description | Selected |
|--------|-------------|----------|
| JSON si FLASK_ENV=production | Alineado con config classes y DEPLOY | ✓ (default Claude) |
| JSON si app.debug == False | Comportamiento actual logging_config | |
| Variable LOG_FORMAT en .env | Control explícito vía env | |

**User's choice:** Pregunta omitida — Claude aplicó default recomendado (FLASK_ENV=production → JSON).

---

## request_id en HTTP

| Option | Description | Selected |
|--------|-------------|----------|
| Activar middleware RequestID en app.py | Filtro ya existe; falta middleware | ✓ (default Claude) |
| Solo filtro sin middleware | request_id vacío o inconsistente | |

**User's choice:** Área seleccionada para discutir; sin respuesta explícita → default Claude.

---

## Alcance del cambio

| Option | Description | Selected |
|--------|-------------|----------|
| app.py + views/utils + handler 500 | Alcance mínimo productivo | ✓ (default Claude) |
| Incluir print banner y CLI scripts | Más ruido, poco valor operativo | |
| Migrar app_simple/app_complex | Legacy entry points | |

**User's choice:** Área seleccionada; default Claude — excluir print CLI y legacy apps.

---

## Claude's Discretion

- bind_contextvars(user_id) en requests autenticados
- Processor chain tweaks
- Tests de logging opcionales

## Deferred Ideas

- Sentry breadcrumbs (Phase 14)
- request_id en rate limit Redis (Phase 15)
