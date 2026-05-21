# Phase 14: Monitorización Sentry - Discussion Log

> **Audit trail only.** Decisions captured in CONTEXT.md.

**Date:** 2026-05-21
**Phase:** 14-monitorizacion-sentry
**Areas discussed:** Activación, Contexto, Alcance, Config

---

## Cuándo activar Sentry

| Option | Description | Selected |
|--------|-------------|----------|
| Solo si SENTRY_DSN definido | Opt-in puro | ✓ (Claude default) |
| SENTRY_DSN + production | Doble gate | |
| El que tú quieras | Delegado | ✓ user |

**User's choice:** "el que tú quieras" → init solo con SENTRY_DSN no vacío.

---

## Contexto en eventos

| Option | Description | Selected |
|--------|-------------|----------|
| request_id + user_id + scrub PII | Correlación Phase 13 | ✓ (Claude default) |
| Solo request_id | | |
| El que tú quieras | Delegado | ✓ user |

---

## Errores vs performance

| Option | Description | Selected |
|--------|-------------|----------|
| Solo errores | Sin traces | ✓ (Claude default) |
| Errores + traces | | |
| El que tú quieras | Delegado | ✓ user |

---

## Variables y release

| Option | Description | Selected |
|--------|-------------|----------|
| DSN + environment + APP_VERSION release | Estándar | ✓ (Claude default) |
| Solo SENTRY_DSN | | |
| El que tú quieras | Delegado | ✓ user |

---

## Claude's Discretion

- `before_send` filter health endpoints
- Prueba unitaria con mock de init (opcional)

## Deferred Ideas

- Performance tracing, Sentry in CI
