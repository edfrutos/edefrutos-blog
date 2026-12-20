---
phase: 45-asistente-editor
plan: 02
status: complete
completed: 2026-12-08
---

# 45-02 — Interfaz del asistente

- `templates/admin/post_form.html`: sección "Asistente de IA" (oculta sin JS) con Reescribir/Resumir/Corregir, "Proponer metadatos", Cancelar, estado `role="status"`, alerta `role="alert"`, propuesta en `<pre aria-busy>` con Aceptar/Descartar y lista `<dl>` de metadatos con "Usar …", "Usar todas" y "Descartar". IA desactivada: motivo visible y botones `disabled`. Campo oculto `ai_assisted`. `window.postEditor = easyMDE` en el script existente.
- `static/js/admin-ai-assist.js` (externo, `defer`): ámbito selección/texto completo anunciado en el hint; la propuesta se aplica con `cm.replaceRange()` (deshacible) solo si el rango guardado conserva el texto original; si cambió, avisa y no pisa nada. Descartar no toca editor ni campos. Foco: a "Aceptar" al terminar, al título tras "Usar todas", al botón de origen al descartar.
- `static/css/app.css`: bloque `ai-assist__*` con tokens; la propuesta reutiliza `.ai-draft__preview`.
- Tests: `tests/unit/views/test_admin_ai_assist_template.py` (4) y `tests/e2e/test_ai_assist.py` (4, Chromium): descartar/aceptar sobre selección con teclado, texto cambiado no se sobrescribe, metadatos → campos → entrada "IA asistida", error con alerta.
