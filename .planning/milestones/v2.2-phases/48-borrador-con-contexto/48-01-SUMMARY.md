---
phase: 48-borrador-con-contexto
plan: 01
status: complete
completed: 2026-12-15
---

# 48-01 — Borrador con contexto

- `utils/destinations/net.py`: `validate_page_url()` (admite query, quita fragmento) y `_check_host()` compartido con `validate_base_url()`.
- `utils/ai/sources.py`: `fetch_source_page()` (redirecciones revalidadas, errores por estado, tipos admitidos, charset) y `extract_html_text()`; `SourcePage`, `SourceError`.
- `utils/ai/drafts.py`: campos `instructions` (prompt, ≤ 5000), `source_url`, `context` (≤ 50 000); tema opcional; `build_draft_request(options, source)` con material delimitado y `SOURCES_SYSTEM`.
- `views/admin.py`: `_fetch_source()` antes de generar (flash o 400 JSON); título de reserva tema → página → «Borrador».
- `templates/admin/post_ai.html` y `static/js/admin-ai-draft.js`: formulario nuevo y estado «Leyendo la URL…».
- Tests: unit 33 (sources) + 13 (drafts), integración 6, E2E actualizada (el contexto llega al prompt).
