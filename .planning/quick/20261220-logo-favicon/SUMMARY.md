---
status: complete
date: 2026-12-20
---

# Resumen

- Iconos en `static/images/`; uso descrito en DESIGN.md. Sustituyen al cuadrado azul de la cabecera.
- `/favicon.ico` y `/site.webmanifest` (instalable como app, nombre según «Ajustes del blog»).
- `og-default.jpg` nueva, sin el nombre antiguo incrustado. `APP_VERSION = '2.4.0'`, sin migraciones.
- 471 tests unitarios, 137 de integración, 14 E2E y Pyright sin errores; revisión visual en claro, oscuro y móvil.
