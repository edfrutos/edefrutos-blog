---
type: quick
slug: ci-ejecutar-en-main
status: complete
completed: 2026-12-06
---

# Resumen: CI también sobre `main`

- `tests.yml` y `type-check.yml`: `push` a `main` + `workflow_dispatch`.
- `e2e.yml`: `workflow_dispatch` (manual, por coste), con comentario de cómo lanzarlo.
- Verificado: los tres YAML parsean con PyYAML y `on:` tiene los disparadores esperados.
- Pendiente de comprobar en GitHub tras fusionar: que el push a `main` lance Tests y Type Checking.
- `concurrency` con `cancel-in-progress` sigue igual: pushes seguidos a `main` cancelan la ejecución anterior.
