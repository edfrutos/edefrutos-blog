---
status: complete
date: 2026-12-24
---

# Resumen

- Fechas con el mes en español en entrada, listado y perfil (`utils/date_helpers.py`, filtros `long_date`,
  `short_date` y `month_year`).
- Al enviar a WordPress, la imagen destacada (la manual o la primera del texto) se sube a la biblioteca de
  medios y se asigna. Al reenviar se reutiliza por slug (SHA-256 del fichero) y sustituye a la que tuviera la entrada.
- Sin imagen en el blog no se toca la del destino. Externa, ilegible o rechazada: aviso en el historial y la
  entrada se envía igual. Solo se leen imágenes dentro de `static/`.
- Limpieza: borradas `feat/cuentas-usuarios`, `feat/vista-previa-borradores` y su worktree.
- Versión 2.7.0, sin migraciones ni variables nuevas.

## Comprobado
- Unitarias, integración, 14 E2E y Pyright.
- Envío, reenvío y reenvío sin imagen contra un WordPress real en Docker: un solo fichero en medios.
