---
phase: 48-borrador-con-contexto
status: passed
verified: 2026-12-15
---

# Phase 48 — Verificación

| Criterio | Resultado | Evidencia |
|---|---|---|
| Prompt, URL o contexto (al menos uno), combinables | ✅ | `test_parse_accepts_any_single_source_without_topic`, `test_stream_with_context_only`, `test_stream_with_url_uses_page_text`, E2E |
| URL con protección SSRF y redirecciones revalidadas | ✅ | `test_page_url_rejects_unsafe`, `test_fetch_rejects_redirect_to_internal_host`, `test_stream_internal_url_rejected_without_request` |
| Fallo de la URL → mensaje claro, sin llamar a la IA | ✅ | `test_stream_url_error_returns_400_without_calling_ai`, `test_form_post_url_error_keeps_values` |
| Material delimitado y tratado como datos | ✅ | `test_build_request_wraps_context_and_page`, `test_material_cannot_close_its_delimiters` |

Comprobación manual: extracción de páginas reales de edefrutos.me con el cliente real (sin IA); el feed RSS se rechaza como tipo no admitido.

Suite: unit + integración en verde, E2E 12 passed, Pyright strict 0 errores.
