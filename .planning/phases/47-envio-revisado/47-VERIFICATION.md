---
phase: 47-envio-revisado
status: passed
verified: 2026-12-08
---

# Phase 47 — Verificación

## Criterios de éxito (ROADMAP)

| # | Criterio | Resultado | Evidencia |
|---|---|---|---|
| 1 | El envío crea la entrada en el estado configurado del destino (borrador por defecto) y guarda ID y URL remotos | ✅ | `test_send_creates_post_with_destination_status_and_tag_ids`, `test_first_send_creates_remote_draft_and_records_it`, E2E `test_send_and_resend_post` |
| 2 | Reenviar actualiza la misma entrada remota | ✅ | `test_resend_updates_same_remote_post_without_status`, `test_resend_updates_same_remote_post`, `test_failed_send_does_not_break_later_update`, E2E |
| 3 | Tests con un servidor WordPress simulado; ninguna petición real en CI | ✅ | `FakeHttpClient` en unit, integración y E2E; el cliente real solo se usa en tests que fallan antes de conectar |

## Requisitos

| ID | Estado | Dónde |
|---|---|---|
| SEND-01 | ✅ | `views/sends.py` (admin, destino activo, confirmación de revisión) |
| SEND-02 | ✅ | `render_post_markdown`, `build_post_payload`, `send_post` (título, extracto, etiquetas; imágenes con URL absoluta) |
| SEND-03 | ✅ | `PostSend`, `last_remote_id`, historial en la página de envío |
| SEND-04 | ✅ | `test_send_http_errors`, `test_send_timeout_is_unreachable`, `test_error_is_recorded_and_cms_keeps_working`, `test_send_rejected_shows_plain_remote_message` |

## Suite

502 passed, 21 deselected · E2E 12 passed · Pyright strict 0 errores. No se ha probado contra un WordPress real.
