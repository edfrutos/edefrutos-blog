---
phase: 47-envio-revisado
plan: 01
status: complete
completed: 2026-12-08
---

# 47-01 — Envío revisado

- `utils/markdown_helpers.render_post_markdown()` (el filtro Jinja `markdown` la usa).
- `utils/destinations/payload.py`: `build_post_payload()` (HTML con URLs absolutas, extracto ≤ 160, etiquetas).
- `WordPressClient.send_post()`: crea (201) o actualiza (200, sin `status`); 404/410 al actualizar → crea otra con aviso; etiquetas buscadas/creadas (`term_exists` aprovechado; sin permiso → aviso). `SendResult` con código, mensaje, acción, ID/URL/estado remotos y avisos.
- `models/post_send.py` (`PostSend`, `last_remote_id`) + migración `i47postsends01`; relaciones en cascada desde `Post.sends` y `Destination.sends`.
- `views/sends.py`: `GET/POST /admin/post/<id>/send` (destino activo, casilla de revisión obligatoria, historial de los 50 últimos intentos). Enlaces "Enviar" en el panel y "Enviar a…" en la edición.
- Tests: unit 19, integración 13 + 1 (migración), E2E 1.
