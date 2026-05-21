# 11-02 SUMMARY — publicar post + README flujos (TEST-12)

**Completed:** 2026-05-21
**Status:** Done

## Entregables

- `tests/e2e/test_publish_post.py`: publicar con EasyMDE, título `E2E-{uuid}`, visible en `/blog`
- `README.md`: viñeta de flujos cubiertos (login, post, contacto)

## Verificación

- `pytest -o addopts="-ra" -m e2e tests/e2e/test_publish_post.py -q` → passed (vía `logged_in_page`)

## Notas

- Contenido vía `.CodeMirror textarea` con fallback a `#content` con `force=True`.
