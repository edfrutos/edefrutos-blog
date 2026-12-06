---
type: quick
slug: e2e-cache-playwright
created: 2026-12-06
origin: pendientes fuera de alcance de /code-review 7c02351
---

# Quick: instalación de Playwright en `e2e.yml`

## Problema

- La caché de `~/.cache/ms-playwright` usa `hashFiles('requirements.txt')`, pero
  `playwright>=1.49.0` no está fijado: con la misma clave puede llegar otra versión
  que espera otro navegador, se descarga igualmente y la caché nunca se renueva.
- Se instala Chromium completo aunque la suite corre headless.
- `--with-deps` (apt) corre siempre; eso no se puede cachear.

## Cambios

1. Clave de caché con la versión de `playwright` instalada.
2. `--only-shell`: solo `chromium-headless-shell` (Playwright ≥ 1.49).
3. Sin caché: `install --with-deps --only-shell chromium`; con caché:
   `install-deps chromium` (solo apt).

## Fuera de alcance

- Ejecutar el job en la imagen `mcr.microsoft.com/playwright/python` (evitaría apt,
  pero obliga a fijar la versión de playwright en `requirements.txt`).

## Verificación

YAML válido; ejecutar `e2e.yml` dos veces en la rama (fallo y acierto de caché).
