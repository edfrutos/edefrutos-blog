---
phase: 44-borradores-ia
status: passed
verified: 2026-12-07
---

# Phase 44 — Verificación

## Criterios de éxito (ROADMAP)

| # | Criterio | Resultado | Evidencia |
|---|---|---|---|
| 1 | El admin genera un borrador que se ve en streaming y se guarda sin publicar, marcado como generado por IA (migración incluida) | ✅ | `test_stream_saves_unpublished_ai_draft`; E2E `test_ai_draft_generate_review_publish`; migración `g44aiassist01` (`test_ai_assistance_migration_up_and_down` y arranque Docker); Gunicorn gthread entrega los fragmentos uno a uno (44-01 SUMMARY) |
| 2 | Un fallo o rechazo da un mensaje claro y no crea entradas vacías | ✅ | `test_stream_failure_reports_error_and_saves_nothing` (rechazo, truncado, error, sin cuerpo), `test_stream_unexpected_exception_saves_nothing`, `test_client_disconnect_saves_nothing`, E2E del rechazo |
| 3 | E2E con `FakeProvider`: generar → revisar → publicar | ✅ | `tests/e2e/test_ai_draft.py` (2 casos, Chromium) |

## Requisitos

| ID | Estado | Dónde |
|---|---|---|
| GEN-01 | ✅ | `utils/ai/drafts.py`, `views/admin.py` (`post_ai`, `post_ai_stream`), `admin/post_ai.html`, `admin-ai-draft.js` |
| GEN-04 | ✅ | `Post.ai_assistance` + migración; badges en el panel |
| GEN-05 | ✅ | `@admin_required`, CSRF (`test_csrf_required`), límite `scope='ai'` por administrador (`test_rate_limit_per_user_does_not_affect_contact`) |
| AI-03 (UI) | ✅ (borradores) | Formulario y panel muestran el motivo cuando la IA está desactivada; el asistente del editor llega en la fase 45 |

## Suite

328 passed, 15 deselected · E2E 6 passed · Pyright strict 0 errores.
