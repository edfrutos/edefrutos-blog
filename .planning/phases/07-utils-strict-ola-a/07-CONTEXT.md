# Phase 7: Utils strict (Ola A) - Context

**Gathered:** 2026-05-20
**Status:** Ready for planning

<domain>
## Phase Boundary

Endurecer la capa `utils/` para Pyright strict: `mail.py`, `wxr.py`, `rate_limit.py` y `markdown_helpers.py` pasan análisis sin el bloque relajado de `executionEnvironments` para `utils/`. Cada archivo entra en `strict[]` cuando esté limpio; al cerrar la fase se elimina el bloque `utils/` del config.

Fuera de alcance: `views/` (fase 8), eliminación global de `executionEnvironments` (fase 9), cambios de comportamiento HTTP o SMTP real en tests.
</domain>

<decisions>
## Implementation Decisions

### Orden de trabajo (D-01)
- **Secuencia fija:** `rate_limit.py` + `markdown_helpers.py` → `mail.py` → `wxr.py`
- Rationale: quick wins primero validan el flujo incremental; archivos pesados al final con más superficie de error

### Estrategia wxr.py (D-02)
- **API pública estricta:** `generate_wxr` recibe `list[Post]` (no `list[Any]`)
- **XML interno:** ElementTree con casts puntuales en el límite; no TypedDict exhaustivo para nodos WXR

### Transición pyrightconfig (D-03)
- **Incremental por archivo:** añadir cada archivo a `strict[]` cuando `pyright <archivo>` → 0 errores
- **Último paso de fase:** eliminar el objeto `executionEnvironments` cuyo `root` es `utils`
- No big bang: el bloque relajado de `utils/` permanece hasta que mail y wxr estén en `strict[]`

### Política type: ignore (D-04)
- **Sin ignores nuevos por defecto**
- **Excepción permitida:** `# type: ignore[...]` solo con comentario en la línea anterior explicando por qué y cuándo retirarlo
- Preferir stubs en `typings/` o casts en límite antes que ignore

### mail.py — hilo daemon (D-05)
- Tipar `app` como `Flask` desde `current_app._get_current_object()` (cast o anotación explícita)
- Mantener patrón actual: `threading.Thread(target=_worker, daemon=True)` sin cambiar semántica de cola
- No extraer helper `run_in_app_context` en esta fase (evitar refactor lateral)

### CI / tests (D-06)
- No romper `pytest tests/ --cov-fail-under=70` en ningún commit de la fase
- Workflow **Type Checking** debe seguir en verde tras cada incremento en `strict[]`

### Claude's Discretion
- Detalle de stubs adicionales en `typings/` si Pyright lo exige en mail/wxr
- Orden exacto de commits atómicos dentro de cada archivo
- Si `markdown_helpers` o `rate_limit` ya pasan strict sin cambios, commitear `strict[]` sin edits de código

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Type safety rollout
- `.planning/intel/PYRIGHT-ROLLOUT.md` — Ola A, prioridades mail/wxr, criterios de salida, stubs existentes
- `pyrightconfig.json` — `strict[]` actual y bloque `executionEnvironments` para `utils/`

### Requirements & roadmap
- `.planning/REQUIREMENTS.md` — TYPE-06, TYPE-07
- `.planning/ROADMAP.md` — Phase 7 success criteria

### Code targets
- `utils/mail.py` — `enqueue_message`, `mail_config_status`, cola en hilo
- `utils/wxr.py` — `generate_wxr`, export WordPress XML
- `utils/rate_limit.py` — decorador `rate_limited` (tests unitarios existentes)
- `utils/markdown_helpers.py` — helpers de imagen Markdown
- `typings/` — stubs Flask-Mail, etc.

### Tests (no regresión)
- `tests/unit/utils/test_rate_limit.py`
- `tests/unit/utils/` — cobertura existente fase 5

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `typings/flask_mail.py`, `typings/flask_wtf/` — ampliar si hace falta en mail
- `utils/image_helpers.py`, `utils/logging_config.py` — ya en `strict[]`; patrón a seguir
- Tests unitarios de `rate_limit` y `markdown` — red de seguridad

### Established Patterns
- Rollout por capas: CI verde con relajación temporal, endurecer sin tocar views aún
- `current_app._get_current_object()` ya usado en mail para contexto en hilo
- Correcciones previas: `str()` en smtp.login, timezone-aware en wxr

### Integration Points
- `views/main.py`, `views/auth.py` importan mail y rate_limit — solo tipos, sin cambiar contratos
- `views/admin.py` puede usar wxr export — `generate_wxr` pasará a `list[Post]`

</code_context>

<specifics>
## Specific Ideas

- Seguir literalmente la Ola A de PYRIGHT-ROLLOUT salvo donde este CONTEXT lo refine (orden quick wins → mail → wxr)
- Comando de verificación por archivo: `pyright utils/<file>.py` antes de añadir a `strict[]`

</specifics>

<deferred>
## Deferred Ideas

- Helper reutilizable `run_in_app_context` — posible en fase 8 si views lo necesita
- TypedDict exhaustivo para nodos WXR — solo si public_api no basta
- Eliminación del bloque `views/` en executionEnvironments — fase 8
- `pyright` global 0 errores sin executionEnvironments — fase 9

</deferred>

---

*Phase: 07-utils-strict-ola-a*
*Context gathered: 2026-05-20*
