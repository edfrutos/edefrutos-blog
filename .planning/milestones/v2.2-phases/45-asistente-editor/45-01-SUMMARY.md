---
phase: 45-asistente-editor
plan: 01
status: complete
completed: 2026-12-08
---

# 45-01 — Backend del asistente

- `utils/ai/assist.py` (strict): `parse_assist_form`/`build_assist_request` (rewrite/summarize/correct, ≤ 20 000 caracteres, `operation_name='assist_<acción>'`), `clean_assist_output` (quita una valla que envuelva todo el texto; vacío → `AIInvalidOutputError`), `PostMetadata` + `parse_metadata_form`/`build_metadata_request` (contenido ≤ 50 000, se envían 20 000) y `normalize_metadata` (título ≤ 200 o el actual, meta con `truncate_meta_description`, etiquetas en minúsculas sin comas ni duplicados, ≤ 40 car., máx. 6).
- `views/admin.py`: `POST /admin/post/ai/assist` (SSE `chunk`/`done {text}`/`error`, no guarda nada) y `POST /admin/post/ai/metadata` (JSON; 502 con `user_message` ante cualquier `AIError`). Mismo `@admin_required` + `rate_limited(scope='ai')` que la fase 44 (el límite es común a todas las acciones de IA).
- `ai_assisted=1` en el formulario → `ai_assistance='assisted'` en `post_new` y en `post_edit` solo si era `None` (un borrador `'generated'` lo sigue siendo). `_render_post_form()` pasa las acciones y el estado de la IA a la plantilla.
- Tests: `tests/unit/utils/test_ai_assist.py` (27) y `tests/integration/test_admin_ai_assist.py` (16).

Desviación: importar `truncate_meta_description` trae Flask a `utils/ai/assist.py` (a diferencia de `drafts.py`); se acepta para usar exactamente la misma regla de los 160.
