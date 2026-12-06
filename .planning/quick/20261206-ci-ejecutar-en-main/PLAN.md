---
type: quick
slug: ci-ejecutar-en-main
created: 2026-12-06
origin: cierre de /code-review 7c02351 — los push directos a main no pasaron por CI
---

# Quick: CI también sobre `main`

## Problema

`tests.yml`, `type-check.yml` y `e2e.yml` solo se disparan con `pull_request`.
Un push directo a `main` (o un fast-forward local) no ejecuta ninguna
comprobación, y no hay forma de lanzarlas a mano.

## Cambios

1. `tests.yml` y `type-check.yml`: añadir `push: branches: [main]` y
   `workflow_dispatch`. Son rápidos; conviene que corran en cada push a `main`.
2. `e2e.yml`: solo `workflow_dispatch`. Instala navegadores y dependencias de
   sistema en cada ejecución; se lanza a mano con
   `gh workflow run e2e.yml --ref main`.

## Fuera de alcance

- `benchmarks.yml` y `postgresql.yml`: ya tienen `workflow_dispatch`.
- Cachear Playwright en `e2e.yml`.

## Verificación

- Los tres YAML parsean y `on:` contiene los disparadores esperados.
- Tras fusionar: el push a `main` lanza Tests y Type Checking.
