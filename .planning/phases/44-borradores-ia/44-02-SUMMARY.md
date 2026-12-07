---
phase: 44-borradores-ia
plan: 02
status: complete
completed: 2026-12-07
requirements: [GEN-01, GEN-04]
---

# 44-02 — Interfaz, panel, Gunicorn gthread y E2E

## Hecho

- **`static/js/admin-ai-draft.js`** (IIFE, sin dependencias): intercepta el envío, hace `fetch` POST con `FormData` (incluye `csrf_token`), lee `response.body` con `TextDecoder` y un parser SSE mínimo; `chunk` → `textContent` (nunca `innerHTML`), `done` → navega al editor, `error` → alerta. Errores HTTP: muestra los errores del JSON o un mensaje según el código (400/403/429/503). Botón "Cancelar" con `AbortController` (el servidor ve la desconexión y no guarda). Desactiva el formulario mientras genera. Sin `fetch`/`TextDecoder` el formulario hace el POST normal.
- **`admin/post_ai.html`:** región `role="status"` para el progreso, `role="alert"` para errores, vista previa `<pre>` con `aria-busy` y enfocable, script externo con `defer`, sin estilos inline.
- **CSS:** `.ai-draft__*`, `.badge-ai` con tokens existentes y regla global `[hidden] { display: none !important; }` (`.flash` y `.btn` declaran `display`; ningún otro código usaba `hidden`).
- **Panel:** "Nueva entrada con IA" junto a "Nuevo post"; con la IA desactivada, botón con `aria-disabled` y el motivo en `title` y en texto para lectores de pantalla (parte de UI de AI-03). Badges "IA" (`generated`) e "IA asistida" (`assisted`).
- **Despliegue:** `Dockerfile` y systemd (`DEPLOY.md` §8) con `--worker-class gthread --threads 4 --timeout 120`; Nginx `proxy_read_timeout 300s` con la explicación del SSE y `X-Accel-Buffering`; `AI_RATE_LIMIT_PER_HOUR` documentada; `run_flask.sh` pasa `ANTHROPIC_API_KEY`/`AI_*` por nombre (`-e VAR`), sin escribir la clave en la línea de órdenes.
- **E2E (`tests/e2e/test_ai_draft.py`):** generar → aviso en el editor → publicar → visible en `/blog`; y rechazo → vista previa con los fragmentos, alerta, formulario reactivado y ninguna entrada nueva. Fixture `fake_ai`.

## Verificación

- `pytest`: **328 passed, 15 deselected**; E2E (Chromium headless): **6 passed**; Pyright strict: 0 errores.
- Imagen Docker construida y arrancada: `Using worker: gthread`, `/health` 200 y la migración `g44aiassist01` aplicada al arrancar (columna `ai_assistance` presente).

## Pendiente fuera de esta fase

- Probar con la API real desde el navegador (`ANTHROPIC_API_KEY` en `.env`, `flask run` o `IMAGE=flask-blog ./run_flask.sh`).
- En producción, aplicar el cambio de `ExecStart` (gthread) y `proxy_read_timeout 300s` del `DEPLOY.md`.
