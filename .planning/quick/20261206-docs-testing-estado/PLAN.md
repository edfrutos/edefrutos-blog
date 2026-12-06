---
type: quick
slug: docs-testing-estado
created: 2026-12-06
origin: pendientes fuera de alcance de /code-review 7c02351
---

# Quick: documentación de tests y estado al día

## Problema

- `.planning/codebase/TESTING.md` (2026-05-20) describe el script previo a pytest
  (`test_functional.py`, "directorio tests/ vacío") e incluye una contraseña de la
  BD local de desarrollo.
- `PROJECT.md` "Current State": 183 tests, CI "cinco workflows en paralelo".
- `Flask Blog CMS.md`: afirma que los cinco workflows corren en cada push/PR.

## Cambios

1. Reescribir `TESTING.md` desde el estado real: comandos, inventario por grupo,
   conftests por nivel, patrones, CI y huecos.
2. `PROJECT.md`: tests, CI, seed admin, canonical paginado, Docker.
3. `Flask Blog CMS.md`: línea de CI con los disparadores reales.

## Fuera de alcance

- `CLAUDE.md` (sección generada por GSD) y `BLACKBOX.md` también citan
  `test_functional.py` como suite principal.
